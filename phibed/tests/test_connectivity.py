# phibed/tests/test_connectivity.py
# -*- coding: utf-8 -*-
"""The connection matrix: LC-16 closed by machine-checking the corpus map.

LC-16 (docs/2026-11-30-FULL-CONNECTION-AND-DO-DONE-PLAN.md) reads:
"Connectivity not machine-checked (graph exists, nothing asserts the edges)".
This suite closes it: every required connection of the med-bed graph
(``graphify-out/graph.json``, undirected, node ids snake_case) is asserted
through ``phibed.connectivity`` — the graph DOES the remembering, and these
tests check that nothing loses an edge silently (Law 171: a broken bond is
spoken, never implied).

Verdict: DECLARED. Pass semantics (field-doctor-review P1): a PASS here
asserts the INSTRUMENT agrees with the graph's current state — it never
claims the mesh is complete ahead of the wiring tasks (T03+) that land the
absent edges. The graph was probed at write time (2026-11-30); the pairs in
``KNOWN_MISSING_AT_WRITE_TIME`` are real found gaps fed to the LC ledger and
reported as data exactly as ``audit()`` reports them. At T24 this list must
be EMPTY: wire the bonds, empty the ledger, and the partition assertion
flips with the world instead of lying about it.

ADR-2026-12-02 CONSEQUENCE (the T24 sign-off, spoken here as obligation 2):
the campaign's ``graphify-out/`` is GITIGNORED by decision — the graph is a
WORKING INSTRUMENT, regenerated on demand by ``graphify update .`` (AST-only,
no API cost), never a tracked artifact. A FRESH CLONE therefore re-runs
``graphify update .`` from the campaign root BEFORE any connectivity
assertion — the matrix re-probes the world instead of trusting a stale map
(without it, ``missing_edges`` speaks ``file_not_found`` as data; the suite
fails loudly, never lies).

Negative-control evidence (the instrument can fail, and did): at RED-2 the
verbatim all-pairs assertion FAILED, naming exactly the four probed-absent
pairs of that hour (two still absent below; the fourth — meldoids→gateway
— was bonded by T16 on 2026-12-01 and the third — diagnos→symbiosis — by
T19 the same day, both moved to the bound face); the two
``NEGATIVE_CONTROLS`` pairs have hundreds of candidate
nodes on BOTH sides yet zero binding edges, proving the report is earned,
not vacuous.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from phibed.connectivity import (
    DEFAULT_GRAPH,
    GraphUnavailable,
    audit,
    missing_edges,
)

GRAPH = DEFAULT_GRAPH

REQUIRED_EDGES = [  # (source-substring, target-substring) in graphify-out/graph.json
    ("live_capture", "ears"), ("ears", "session"), ("session", "diagnos"),
    ("diagnos", "symbiosis"), ("symbiosis", "program"), ("program", "drive"),
    ("program", "squads"), ("squads", "telemetry"), ("session", "field_state"),
    ("atlas", "body"), ("regen", "coherence"), ("meldoids", "gateway"),
    ("reports", "chain"), ("cli", "session"),
]

# Probed against graphify-out/graph.json on 2026-11-30 (the LC-16 closure
# write): genuinely unbound then. Found gaps for the LC ledger — T03+
# lands them; T24 leaves this list empty. T16 (2026-12-01) REMOVED
# ("meldoids", "gateway") from this partition: the bond landed for real —
# phibed/meldoids/compiler.py now imports the gateway profile layer
# (graphify re-probe: 5 binding edges, e.g.
# phibed_meldoids_compiler -> phibed_gateway_eigenstate_client_profile_transport)
# — so the pair moved to the BOUND face below (derived, never duplicated).
# T19 (2026-12-01) REMOVED ("diagnos", "symbiosis") the same honest way:
# the bond landed for real — the one-scan verdict face
# (phibed/diagnoses/readout.py, LC-06) now imports the symbiosis face (the
# feed's foundry row as the fold's DECLARED sense, T15's declarations
# consumed as declarations) — graphify re-probe: 1 binding edge,
# phibed_diagnoses_readout -> phibed_symbiosis.
# T25 (2026-12-02) REMOVED the LAST TWO ("live_capture", "ears") and
# ("ears", "session"): both bonds landed FOR REAL — the T24 residue
# (the connections report §2) closed by genuine consumption, never a
# dead import. THE BINDING EVIDENCE (graphify update . re-run from the
# campaign root AFTER the code edits: 9,219 nodes / 18,821 edges /
# 1,655 communities; audit() over the full required list → ok=True,
# missing=[]):
#  * ("live_capture", "ears") — the capture boundary consumes the ears
#    face BEFORE the seal: phibed/sniffer/live_capture.py imports
#    phibed.ears.contract.check_contract + phibed.ears.wifi_ear.
#    CERTIFIED_MODULES (ear_contract_refusal, called every poll; a
#    contract-violating CSI is refused AS DATA, never sealed — pinned in
#    phibed/tests/test_seam_wiring.py). Binding edges:
#    phibed_sniffer_live_capture -> phibed_ears_contract,
#    phibed_sniffer_live_capture -> phibed_ears_contract_check_contract.
#  * ("ears", "session") — the room-truth assembly consumes the ears
#    face through the session-map estate's OWN face: phibed/cli.py's
#    _assemble_session_map (the ONE construction point) calls
#    phibed/session_map.py::room_ears_state, which asks the wifi ear's
#    state face (WifiEar.read) and re-checks the serialized verdict
#    through check_contract; the map carries the ear's OWN LIVE/DROPPED
#    verdict + spoken reason (pinned in test_seam_wiring.py). Binding
#    edges: phibed_session_map -> phibed_ears_contract,
#    phibed_session_map -> phibed_ears_wifi_ear,
#    phibed_cli_assemble_session_map -> phibed_session_map_room_ears_state.
KNOWN_MISSING_AT_WRITE_TIME = []

# Derived, never duplicated: the bound face of the matrix is the complement
# of the known-missing face. Wiring tasks edit ONLY KNOWN_MISSING_AT_WRITE_TIME
# (delete an entry when its bond lands) and both consumers below follow.
BOUND_PAIRS = [p for p in REQUIRED_EDGES if p not in KNOWN_MISSING_AT_WRITE_TIME]

# Control validity: both locators hit abundant node ids (teeth=263,
# symbiosis=53; reports=160, meldoids=111) yet NO stored edge binds either
# pair — absence is the graph's answer, not the locators being empty.
NEGATIVE_CONTROLS = [
    ("teeth", "symbiosis"),
    ("reports", "meldoids"),
]


def _as_pairs(report):
    """Normalized (lowercased) (src, dst) tuples of a missing-edges report —
    the resolver echoes callers' locators folded to its case-insensitive
    matching form, so comparisons fold identically."""
    return [tuple(part.lower() for part in entry["required"]) for entry in report]


def test_every_required_edge_exists_in_graph():
    """Every required bond is accounted for: the instrument's missing-report
    equals today's probed state EXACTLY — no invented losses, no unspoken
    losses, payloads in contract shape. (Truthful-instrument form per plan
    Step 4; RED-2 evidence documented in the module docstring.)"""
    miss = missing_edges(REQUIRED_EDGES, graph=GRAPH)
    assert _as_pairs(miss) == KNOWN_MISSING_AT_WRITE_TIME
    for entry in miss:
        assert set(entry) == {"required", "reason"}
        assert entry["reason"] == "no edge binds them"


def test_required_matrix_partitions_without_drift():
    """The two faces of the matrix are an exhaustive, disjoint partition of
    the required list — so editing KNOWN_MISSING_AT_WRITE_TIME (T03+ wiring,
    emptied at T24) can never silently strand or duplicate a pair."""
    bound, missing = set(BOUND_PAIRS), set(KNOWN_MISSING_AT_WRITE_TIME)
    assert bound | missing == set(REQUIRED_EDGES)
    assert bound.isdisjoint(missing)


@pytest.mark.parametrize("pair", BOUND_PAIRS)
def test_known_bound_pairs_still_bind(pair):
    """Each pair probed PRESENT at write time reports zero misses — today,
    and after any future lane rewiring (the regression net for lost edges)."""
    assert missing_edges([pair], graph=GRAPH) == []


def test_negative_controls_are_spoken_absent():
    """Abundant candidates on both sides, zero binding edges: the instrument
    earns every 'no edge binds them', it does not print a lucky green."""
    miss = missing_edges(NEGATIVE_CONTROLS, graph=GRAPH)
    assert _as_pairs(miss) == NEGATIVE_CONTROLS


def test_audit_face_on_the_real_graph():
    """``audit`` is the face the CLI/report consumes: ok/missing/counts,
    never a raw exception, on the healthy path."""
    report = audit(REQUIRED_EDGES, graph=GRAPH)
    assert report["graph_error"] is None
    assert report["ok"] is True  # T25: all 16 required bonds bind — the
    # partition's missing face is empty (the last two pairs landed for
    # real: the capture boundary + the room-truth assembly consume the
    # ears face; evidence in the KNOWN_MISSING comment above)
    assert _as_pairs(report["missing"]) == KNOWN_MISSING_AT_WRITE_TIME
    # Build-record floors (probed 6,371 nodes / 15,637 edges, 2026-11-30):
    # floors catch catastrophic truncation without pinning rebuild churn.
    assert isinstance(report["n_nodes"], int) and report["n_nodes"] >= 6000
    assert isinstance(report["n_edges"], int) and report["n_edges"] >= 15000
    assert audit([("cli", "session")], graph=GRAPH)["ok"] is True


# --- graph-error contract: failure as data, loud or structured, never silent

def test_missing_graph_file_reports_as_data(tmp_path):
    """Audit survives a missing graph (CI-future): structured graph_error,
    zeroed counts — and the raw face raises the TYPED error, no import-level
    crash anywhere."""
    ghost = str(tmp_path / "absent_graph.json")
    report = audit([("session", "diagnos")], graph=ghost)
    assert report["ok"] is False
    assert report["missing"] == []
    assert report["n_nodes"] == 0 and report["n_edges"] == 0
    err = report["graph_error"]
    assert err["error"] == "file_not_found" and Path(err["path"]).name == "absent_graph.json"
    assert err["detail"]

    with pytest.raises(GraphUnavailable) as raised:
        missing_edges([("session", "diagnos")], graph=ghost)
    assert raised.value.kind == "file_not_found"


@pytest.mark.parametrize(
    "broken,expected_kind",
    [
        ('{"nodes": [trunc', "malformed_json"),
        ('{"nodes": [{"id": 5}], "links": []}', "malformed_schema"),
        ('{"nodes": [], "links": [{"source": "a"}]}', "malformed_schema"),
        ('"just a string"', "malformed_schema"),
    ],
)
def test_unusable_graph_reports_as_data(tmp_path, broken, expected_kind):
    bad = tmp_path / "graph.json"
    bad.write_text(broken, encoding="utf-8")
    report = audit([("session", "diagnos")], graph=str(bad))
    assert report["ok"] is False
    assert report["graph_error"]["error"] == expected_kind
    assert report["graph_error"]["detail"]


@pytest.mark.parametrize(
    "graph_arg,expected_kind,detail_fragment",
    [
        # On Windows/Py3.11 the embedded null fires inside Path.resolve()
        # (probed: "ValueError: stat: embedded null character in path"), so
        # the resolve-guard stamps it bad_request — the cause is named in
        # the detail either way it arrives.
        ("nu" + chr(0) + "ll_graph.json", "bad_request", "embedded null"),
        (123, "bad_request", "unusable graph locator 123"),
        (None, "bad_request", "unusable graph locator None"),
    ],
)
def test_hostile_graph_locators_survive_as_data(graph_arg, expected_kind, detail_fragment):
    """TOTAL survival of the audit face (Law 171): a hostile graph= locator —
    embedded-null path, an int, None — must come back as a structured
    graph_error with zeroed counts, NEVER as a raised ValueError/TypeError
    escaping into the caller's lap."""
    report = audit([("session", "diagnos")], graph=graph_arg)
    assert report["ok"] is False
    assert report["missing"] == []
    assert report["n_nodes"] == 0 and report["n_edges"] == 0
    err = report["graph_error"]
    assert err["error"] == expected_kind
    assert detail_fragment in err["detail"]
    assert err["path"]  # honest display: resolved path or escaped repr


def test_raw_face_raises_typed_error_on_hostile_locator():
    """The raw missing_edges face may raise — but TYPED, per its contract:
    a hostile graph= locator surfaces as GraphUnavailable(kind='bad_request')
    with the cause named, never as a bare TypeError leaking up the stack."""
    with pytest.raises(GraphUnavailable) as raised:
        missing_edges([("session", "diagnos")], graph=123)
    assert raised.value.kind == "bad_request"
    assert "unusable graph locator" in raised.value.detail


def test_bad_locators_are_caller_errors_not_graph_truth():
    """An unusable required pair is a REQUEST defect: audited as data
    ('bad_request') with the graph counts PRESERVED (the map was consulted
    and is fine; the request wasn't), raised loudly off the raw face —
    never rendered as a phantom 'missing' edge."""
    for locator in [("", "x"), ("x", ""), ("solo",), "oops", [42]]:
        report = audit([locator], graph=GRAPH)
        assert report["ok"] is False
        assert report["graph_error"]["error"] == "bad_request"
        assert report["missing"] == []
        assert report["n_nodes"] >= 6000 and report["n_edges"] >= 15000
    with pytest.raises(ValueError):
        missing_edges([42], graph=GRAPH)


# --- matcher semantics + loader refresh on a synthetic map (deterministic)

def _write_graph(path: Path, links):
    """Tiny two/three-node graph fixture: A(alpha_beta) B(gamma_delta)
    E(epsilon_zeta); links given as (source_id, target_id) tuples."""
    nodes = [{"id": nid, "label": nid.replace("_", " ").title()}
             for nid in ("alpha_beta_node", "gamma_delta_node", "epsilon_zeta_node")]
    payload = {"directed": False, "multigraph": False, "graph": {},
               "nodes": nodes,
               "links": [{"source": s, "target": t, "relation": "calls"} for s, t in links]}
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_matcher_orientation_and_case_then_loader_refresh(tmp_path):
    graph = tmp_path / "graph.json"
    # Stored FORWARD A-B satisfies required (ALPHA, DELTA) case-insensitively;
    # stored REVERSED E-A satisfies required (alpha, EPSILON); E-Gamma is
    # probed-unbound on this map. Missing report preserves input order.
    _write_graph(graph, [("alpha_beta_node", "gamma_delta_node"),
                         ("epsilon_zeta_node", "alpha_beta_node")])
    required = [("ALPHA", "DELTA"), ("alpha", "EPSILON"), ("epsilon", "gamma")]
    assert _as_pairs(missing_edges(required, graph=str(graph))) == [("epsilon", "gamma")]

    # Mutate the map on disk (drop both A-B and E-A bonds) and bump mtime:
    # the cached load must refresh — the dropped bonds are now spoken.
    _write_graph(graph, [])
    st = os.stat(graph)
    os.utime(graph, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000))
    report = audit(required, graph=str(graph))
    assert report["ok"] is False
    assert report["n_nodes"] == 3 and report["n_edges"] == 0
    expected = [(a.lower(), b.lower()) for a, b in required]
    assert _as_pairs(report["missing"]) == expected


# --- T03 add-ons: the Law-171 survival widened (probed 2026-11-30) ----------

def test_binary_graph_is_malformed_json_not_a_crash(tmp_path):
    """PROBED: a NON-UTF-8 graph (a .zip renamed .json, a UTF-16 leftover)
    crashed the audit face with a bare UnicodeDecodeError — the decode
    error is a ValueError, not the OSError/JSONDecodeError family the
    parser caught. Now it is a SPOKEN malformed_json, both faces."""
    binary = tmp_path / "graph.json"
    binary.write_bytes(b"\xff\xfe{\xfe\xff}")
    report = audit([("session", "diagnos")], graph=str(binary))
    assert report["ok"] is False
    assert report["missing"] == []
    assert report["n_nodes"] == 0 and report["n_edges"] == 0
    assert report["graph_error"]["error"] == "malformed_json"
    assert "UTF-8" in report["graph_error"]["detail"]
    with pytest.raises(GraphUnavailable) as raised:
        missing_edges([("session", "diagnos")], graph=str(binary))
    assert raised.value.kind == "malformed_json"


def test_audit_survives_midflight_graph_loss(tmp_path, monkeypatch):
    """PROBED: the audit face re-dispatches ``missing_edges`` (a SECOND
    load), and a GraphUnavailable raised THERE escaped the guard — a
    graph re-breaking between the consult and the check (the TOCTOU
    window) crashed the audit. Pin: the re-break is a SPOKEN graph-side
    error with the counts zeroed, never a raised error."""
    import phibed.connectivity as conn_mod
    graph = tmp_path / "graph.json"
    _write_graph(graph, [("alpha_beta_node", "gamma_delta_node")])

    def _vanish(required, graph=None):
        raise conn_mod.GraphUnavailable(
            "file_not_found", "the graph vanished between the loads")

    monkeypatch.setattr(conn_mod, "missing_edges", _vanish)
    report = conn_mod.audit([("alpha", "delta")], graph=str(graph))
    monkeypatch.undo()
    assert report["ok"] is False
    assert report["missing"] == []
    assert report["graph_error"]["error"] == "file_not_found"
    assert "vanished between the loads" in report["graph_error"]["detail"]
    assert report["n_nodes"] == 0 and report["n_edges"] == 0


def test_default_graph_is_campaign_root_anchored():
    """Pin the corrected default anchor: ``DEFAULT_GRAPH`` resolves from
    THIS module's location to the campaign map — absolute, never a CWD-
    relative promise (the T02-Judged docstring now says what the code
    has always done)."""
    graph = Path(DEFAULT_GRAPH)
    assert graph.is_absolute()
    assert graph.name == "graph.json"
    assert graph.parent.name == "graphify-out"
    # ...anchored beside the phibed package (campaign root / graphify-out)
    assert graph.parents[1].name == Path(__file__).resolve().parents[2].name
