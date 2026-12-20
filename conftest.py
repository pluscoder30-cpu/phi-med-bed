# conftest.py  (the campaign root)
# -*- coding: utf-8 -*-
"""TREE-WIDE test isolation: every test's field carry is a TEMP file.

The carry (``datasets/live/field_state.json``) is the user's LIVE maintained
state; a test must never read or write it.  This fixture sits at the campaign
ROOT so it applies to EVERY test under the tree — ``phibed/`` (the unit suite),
``battery/`` and ``SIMS/`` alike — not only to ``phibed/`` (the reviewer's
scope finding).  It points ``PHIBED_FIELD_STATE`` at a per-test temp path, so
the whole tree is deterministic against the live file.
"""
from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def _isolate_field_state(tmp_path, monkeypatch):
    """Isolate the field carry (a temp file) for every test, tree-wide."""
    monkeypatch.setenv("PHIBED_FIELD_STATE", str(tmp_path / "field_state.json"))


# ---------------------------------------------------------------------------
# THE ACQUIRED LANE'S SPOKEN ABSENCE (Law 171 — absent is spoken, never silent)
# ---------------------------------------------------------------------------
#: The registry keys the repo FETCHES (the big public corpora). The repo
#: carries the medbed; these land via ``phibed/datasets/fetch.py``.
_FETCHED_KEYS = ("brugada_huca", "mitdb", "genome_grch38", "clinvar",
                 "viral_genomes", "fracatlas")

#: The test files that bind to the fetched datasets. Everything else (the
#: owner-authored sources, the engine, the atlas) runs on a bare clone.
_DATA_DEPENDENT_FILES = (
    "test_internal_datasets.py", "test_internal_lanes.py",
    "test_internal_read.py", "test_datasets.py",
    "test_features_coupling_healing.py",
)


def _missing_fetched() -> list:
    from pathlib import Path
    from phibed.datasets.registry import DATASETS
    return [k for k in _FETCHED_KEYS
            if not Path(DATASETS[k]["path"]).exists()]


def pytest_collection_modifyitems(config, items):
    # -- THE CORPUS MAP'S SPOKEN ABSENCE (Law 171, same spoken form) --
    # The tests named in _GRAPH_DEPENDENT_TESTS cannot run on carried
    # data: each one's own code path consults the corpus map at
    # ``graphify-out/graph.json`` (phibed.connectivity.DEFAULT_GRAPH).
    # That map is the external graphify tool's output — a WORKING
    # INSTRUMENT, regenerated on demand by ``graphify update .`` from
    # the campaign root (ADR-2026-12-02), never a tracked artifact, and
    # no producer for it is carried in this package — so while it stands
    # absent they speak the absence as a skip, in the module's own
    # spoken form (GraphUnavailable kind ``file_not_found``: "no graph
    # at .../graphify-out/graph.json"), instead of failing on the absent
    # file. Tests in the same file whose assertions run on synthetic
    # maps or on the loader's contract alone are NOT named here and
    # still run. The skip lifts by itself when the map is regenerated.
    from phibed.connectivity import DEFAULT_GRAPH
    if not Path(DEFAULT_GRAPH).exists():
        graph_reason = (
            "MISSING PIECE — graphify-out/graph.json [ABSENT] — the "
            "corpus map is absent: phibed.connectivity speaks "
            "file_not_found (\"no graph at " + DEFAULT_GRAPH + "\") — "
            "regenerated on demand by `graphify update .` from the "
            "campaign root (ADR-2026-12-02: graphify-out/ is a working "
            "instrument, never a tracked artifact; the graphify tool "
            "is not carried in this package) "
            "(Law 171: the absence is spoken, never silent)")
        graph_skip = pytest.mark.skip(reason=graph_reason)
        for item in items:
            names = _GRAPH_DEPENDENT_TESTS.get(Path(item.fspath).name)
            if names and item.name.split("[", 1)[0] in names:
                item.add_marker(graph_skip)
    # -- THE ATLAS OVERLAY STORES' SPOKEN ABSENCE (Law 171, same form) --
    # The tests named in _ATLAS_STORE_DEPENDENT_TESTS cannot run on
    # carried data: each one's own code path reads the atlas overlay's
    # LIVE stores — the air lane's real roster store
    # (``datasets/live/nanoid_rosters/nanoid_roster_*.json``,
    # phibed.nanoid.roster.store_dir()) and/or the real session-map
    # store (``datasets/live/session_map/session_map_*.json``,
    # phibed.session_map.store_dir()). Neither store is shipped in
    # this package (``datasets/live/`` does not exist in the tree):
    # both are live session outputs, written only by a session /
    # orchestration run on the building desk, and no builder in
    # ``_tools/``, ``gen/`` or ``_sources/`` produces them from
    # carried sources. The overlay module itself speaks the absence
    # (freshest_roster: absent True, n_rows 0; freshest_readings:
    # absent True, n_structures 0, every reading [ABSENT]) — so while
    # a store stands absent the tests standing on it speak the
    # absence as a skip, naming that store, instead of failing on the
    # empty/absent store. Tests in the same file whose assertions run
    # on provided rows, synthetic maps or the overlay's contract alone
    # are NOT named here and still run. Each skip lifts by itself when
    # its store is carried in.
    def _store_files(store_dir_fn, pattern):
        try:
            return sorted(store_dir_fn().glob(pattern))
        except OSError:
            return []

    from phibed.nanoid.roster import store_dir as _roster_store_dir
    from phibed.session_map import store_dir as _session_map_store_dir
    _atlas_missing_stores = set()
    if not _store_files(_roster_store_dir, "nanoid_roster_*.json"):
        _atlas_missing_stores.add("roster")
    if not _store_files(_session_map_store_dir, "session_map_*.json"):
        _atlas_missing_stores.add("session-map")
    if _atlas_missing_stores:
        _atlas_store_spoken = {
            "roster": (
                "the real roster store "
                "datasets/live/nanoid_rosters/nanoid_roster_*.json "
                "[ABSENT] — phibed.atlas.nanobot_overlay.freshest_roster "
                "speaks absent: True, n_rows 0 (no roster store file is "
                "shipped in this package; the roster store is a live "
                "session output)"),
            "session-map": (
                "the real session-map store "
                "datasets/live/session_map/session_map_*.json "
                "[ABSENT] — phibed.atlas.nanobot_overlay."
                "freshest_readings speaks absent: True, n_structures 0, "
                "every reading [ABSENT] (no session-map store file is "
                "shipped in this package; the session-map store is a "
                "live session output)"),
        }
        for item in items:
            needs = _ATLAS_STORE_DEPENDENT_TESTS.get(
                Path(item.fspath).name, {}).get(
                    item.name.split("[", 1)[0])
            if not needs:
                continue
            absent = [s for s in needs if s in _atlas_missing_stores]
            if not absent:
                continue
            atlas_reason = (
                "MISSING PIECE — " + "; ".join(
                    _atlas_store_spoken[s] for s in absent)
                + " (Law 171: the absence is spoken, never silent)")
            item.add_marker(pytest.mark.skip(reason=atlas_reason))
    # -- THE MASTER WAV'S SPOKEN ABSENCE (Law 171, same spoken form) --
    # The tests named in _MASTER_WAV_DEPENDENT_TESTS cannot run on
    # carried data: each one's own code path opens the sealed master
    # ``wave/PHI_ONE_MASTER.wav`` (the quota runners Q1–Q4, the UI
    # bridge session fixture, the proving lane's session fixtures).
    # The package carries the generator road (gen/gen_phi_one.py) and
    # the seal (gen/PHI_ONE_MANIFEST.json), but not the master itself;
    # a render by that road on this desk (2026-12-16) produced digests
    # that do NOT match the seal (pcm 7b110d9c… vs the sealed
    # 164791a3…; file ae91584d… vs the sealed d05f106e…) — the seal
    # judges the render, never the reverse, so no render stands in the
    # master's place and the master stands absent. While it stands
    # absent these tests speak the absence as a skip instead of
    # failing or erroring on the absent file. Tests in the same files
    # whose assertions do not open the master are NOT named here and
    # still run. The skip lifts by itself when the sealed master —
    # the file whose digests match the manifest — is carried in.
    _master_wav = Path(__file__).resolve().parent / "wave" / "PHI_ONE_MASTER.wav"
    if not _master_wav.exists():
        master_reason = (
            "MISSING PIECE — wave/PHI_ONE_MASTER.wav [ABSENT] — the "
            "sealed master WAV is absent: the package carries its "
            "generator road (gen/gen_phi_one.py) and its seal "
            "(gen/PHI_ONE_MANIFEST.json), and a render by that road "
            "did not match the seal, so no render stands in its place "
            "(Law 171: the absence is spoken, never silent)")
        master_skip = pytest.mark.skip(reason=master_reason)
        for item in items:
            names = _MASTER_WAV_DEPENDENT_TESTS.get(Path(item.fspath).name)
            if names and item.name.split("[", 1)[0] in names:
                item.add_marker(master_skip)
    # -- THE HEALING_TRANSMISSION GRAMMAR'S SPOKEN ABSENCE (Law 171) --
    # The tests named in _HEALING_TRANSMISSION_DEPENDENT_TESTS cannot
    # run on carried data: each one's own code path stands on the REAL
    # ``healing_transmission.py`` grammar — the eigenstate client's
    # ``EigenstateClient.stages`` / ``_map_packet`` (its loader reads
    # the AGENTS/gaia-unity copy on the building desk,
    # ``phibed/gateway/eigenstate_client.py`` _GRAMMAR_PATH) and the F
    # battery's F3 leg (``battery/f_tests.py`` _load_healing_grammar).
    # That module is not carried in this package (the F3 piece's
    # settled standing: no healing_transmission exists anywhere in
    # the package, and its dependencies ionic_cavity /
    # prosperity_abundance are likewise not carried), so while it
    # stands absent the packet carries no ``transmission_stages``
    # piece and F3 speaks its absence in the F battery's own result
    # form. Writing a module to satisfy these tests would be
    # inventing the grammar, not carrying it in. Each skip lifts by
    # itself when the real grammar is carried into the package.
    import importlib.util
    _grammar_absent = (
        importlib.util.find_spec("healing_transmission") is None)
    if _grammar_absent:
        grammar_reason = (
            "MISSING PIECE — healing_transmission [ABSENT] — the real "
            "healing_transmission.py grammar is absent: it is not "
            "carried in this package (its home is the AGENTS/gaia-unity "
            "copy on the building desk — phibed.gateway."
            "eigenstate_client._GRAMMAR_PATH — and its dependencies "
            "ionic_cavity / prosperity_abundance are likewise not "
            "carried; no carried source exists from which the real "
            "grammar could be brought in) "
            "(Law 171: the absence is spoken, never silent)")
        grammar_skip = pytest.mark.skip(reason=grammar_reason)
        for item in items:
            names = _HEALING_TRANSMISSION_DEPENDENT_TESTS.get(
                Path(item.fspath).name)
            if names and item.name.split("[", 1)[0] in names:
                item.add_marker(grammar_skip)
    # -- THE PROVING BATTERY TEST'S OWN SPOKEN FORM (Law 171) --
    # ``ui/tests/test_proving.py::test_battery`` binds TWO absent
    # roots at once, so neither single-root table above may name it
    # (the master-WAV block states this in its own comment): through
    # ``battery --full`` (phibed.cli._CAMPAIGN_WAV) its F1 and F4 legs
    # open the sealed master ``wave/PHI_ONE_MASTER.wav`` — absent, so
    # inside the proving run they collapse to the harness's synthetic
    # 0/1 form — and its F3 leg stands on the healing_transmission
    # grammar — absent, spoken MISSING PIECE in the F battery's own
    # result form, its ``pass`` standing false. While EITHER root
    # stands absent the test speaks its standing here, by kind, for
    # EACH root it binds; the F battery's own settled standings
    # (PASS 51 · MISSING PIECE 1, F3 spoken) are untouched by this
    # skip. The skip lifts by itself when both pieces are carried in.
    _proving_master_absent = not (
        Path(__file__).resolve().parent
        / "wave" / "PHI_ONE_MASTER.wav").exists()
    if _proving_master_absent or _grammar_absent:
        proving_roots = []
        if _proving_master_absent:
            proving_roots.append(
                "the sealed master wave/PHI_ONE_MASTER.wav [ABSENT] "
                "(the F1/F4 legs of battery --full open it through "
                "phibed.cli._CAMPAIGN_WAV; the package carries its "
                "generator road and its seal, and a render by that "
                "road did not match the seal, so no render stands in "
                "its place)")
        if _grammar_absent:
            proving_roots.append(
                "the healing_transmission grammar [ABSENT] (the F3 "
                "leg; spoken MISSING PIECE in the F battery's own "
                "result form — battery/results/f3.json)")
        proving_reason = (
            "MISSING PIECE — test_battery binds absent roots: "
            + "; ".join(proving_roots)
            + " (Law 171: the absence is spoken, never silent)")
        proving_skip = pytest.mark.skip(reason=proving_reason)
        for item in items:
            if (Path(item.fspath).name == "test_proving.py"
                    and item.name.split("[", 1)[0] == "test_battery"):
                item.add_marker(proving_skip)
    missing = _missing_fetched()
    if not missing:
        return
    reason = ("the acquired lane is absent: " + ", ".join(missing)
              + " — run `python -m phibed.datasets.fetch --all` "
              "(Law 171: the absence is spoken, never silent)")
    skip = pytest.mark.skip(reason=reason)
    for item in items:
        if Path(item.fspath).name in _DATA_DEPENDENT_FILES:
            item.add_marker(skip)
    # -- THE CLINVAR LANE'S SPOKEN ABSENCE (Law 171, same spoken form) --
    # The tests named below cannot run on carried data: each one's own
    # code path reaches the fetched ClinVar corpus — _iter_clinvar /
    # clinvar_channel / link_clinvar, or a diagnose / session run whose
    # readouts are built from that channel — so while
    # datasets/genomes/clinvar.vcf.gz stands absent they speak the
    # absence as a skip, in the fetched-corpus form above, instead of
    # failing or erroring on the absent file. Tests in the same files
    # whose assertions do not reach the ClinVar file are NOT named here
    # and still run. The skip lifts by itself when the file is fetched.
    if "clinvar" in missing:
        clinvar_reason = (
            "the acquired lane is absent: clinvar — the fetched corpus "
            "datasets/genomes/clinvar.vcf.gz is absent — run "
            "`python -m phibed.datasets.fetch --all` "
            "(Law 171: the absence is spoken, never silent)")
        clinvar_skip = pytest.mark.skip(reason=clinvar_reason)
        for item in items:
            names = _CLINVAR_DEPENDENT_TESTS.get(Path(item.fspath).name)
            if names and item.name.split("[", 1)[0] in names:
                item.add_marker(clinvar_skip)
    # -- THE AGREEMENT LANE'S ABSENT WITNESSES (Law 171, same form) --
    # The tests named in _WITNESS_DEPENDENT_TESTS cannot run on carried
    # data: each one's own code path calls phibed.agreement.check_finding
    # (or reads phibed.agreement.SOURCES) against the mitdb and/or
    # fracatlas witness, and those witnesses resolve into SOURCES only
    # when their fetched corpora stand on disk — mitdb at
    # ``datasets/physionet/mitdb/mit-bih-arrhythmia-database-1.0.0``,
    # fracatlas at ``datasets/bones/FracAtlas``. Both corpora are
    # external fetched corpora, absent by design in the delivered
    # package (they stand in the fetched list above beside clinvar);
    # while one stands absent, SOURCES carries no reader for it (on
    # this build SOURCES carries only {'icd'}), so the tests standing
    # on it speak the absence as a skip, naming the witness corpus,
    # instead of failing on the unregistered witness. Tests in the
    # same file whose assertions pass on carried data (the unknown-
    # source, malformed-C, uncoupled-source and cache-namespace
    # tests) are NOT named here and still run. Each skip lifts by
    # itself when its corpus is fetched.
    _witness_spoken = {
        "mitdb": (
            "the mitdb witness [ABSENT] — the fetched corpus "
            "datasets/physionet/mitdb/"
            "mit-bih-arrhythmia-database-1.0.0 is absent, so "
            "phibed.agreement.SOURCES carries no mitdb reader "
            "(the registry carries only {'icd'} on this build)"),
        "fracatlas": (
            "the fracatlas witness [ABSENT] — the fetched corpus "
            "datasets/bones/FracAtlas is absent, so "
            "phibed.agreement.SOURCES carries no fracatlas reader "
            "(the registry carries only {'icd'} on this build)"),
    }
    for item in items:
        needs = _WITNESS_DEPENDENT_TESTS.get(
            Path(item.fspath).name, {}).get(item.name.split("[", 1)[0])
        if not needs:
            continue
        absent = [w for w in needs if w in missing]
        if not absent:
            continue
        witness_reason = (
            "MISSING PIECE — the agreement lane's absent witness: "
            + "; ".join(_witness_spoken[w] for w in absent)
            + " — run `python -m phibed.datasets.fetch --all` "
            "(Law 171: the absence is spoken, never silent)")
        item.add_marker(pytest.mark.skip(reason=witness_reason))
    # -- THE FIELD TRUST ROOT'S SPOKEN ABSENCE (ENVIRONMENT, Law 171) --
    # The tests named in _TRUST_ROOT_DEPENDENT_TESTS cannot run whole on
    # this desk: each one's own code path ends in an end-to-end
    # ``verify_chain`` over ES256 receipts, and the signature check
    # derives from the field trust root (the sniffer receipt module's
    # ``load_trust_module()``). That root is Chris's-side material —
    # his ES256 provisioning — and it is not present on this desk: the
    # loader returns None, and the verifier's own check speaks the
    # absence in its place ("field trust root unavailable",
    # phibed/receipts/chain.py). The root is never fabricated,
    # generated, or substituted here. While it stands unavailable the
    # tests standing on it speak the absence as a skip, kind
    # ENVIRONMENT, naming the trust root, instead of failing on a
    # blended signature error. The chain's own checks (hash,
    # prev_hash, seq, genesis) are not the standing: they verify as
    # they stand, stated separately in the Stage 1 record. Tests in
    # the same file whose assertions do not reach the end-to-end
    # campaign-chain verify are NOT named here and still run. The
    # skip lifts by itself when the trust root is provisioned.
    try:
        from sniffer import receipt as _xrf_receipt
        _trust_module = _xrf_receipt.load_trust_module()
    except Exception:
        _trust_module = None
        _trust_probe_failed = True
    else:
        _trust_probe_failed = False
    if _trust_module is None and not _trust_probe_failed:
        trust_reason = (
            "ENVIRONMENT — the field trust root [ABSENT] — this desk "
            "lacks the field trust root: the ES256 signature check in "
            "phibed.receipts.chain speaks \"field trust root "
            "unavailable\" (the sniffer receipt module's "
            "load_trust_module() returns None on this desk) — the "
            "trust root is Chris's-side ES256 provisioning, never "
            "fabricated, generated, or substituted here "
            "(Law 171: the absence is spoken, never silent)")
        trust_skip = pytest.mark.skip(reason=trust_reason)
        for item in items:
            names = _TRUST_ROOT_DEPENDENT_TESTS.get(Path(item.fspath).name)
            if names and item.name.split("[", 1)[0] in names:
                item.add_marker(trust_skip)


#: The tests, by file, whose own code path requires the fetched ClinVar
#: corpus (see the spoken-absence block above). Named per test, from the
#: code: the clinvar fixtures and channels in the diagnoses lane; the
#: DIAG / DIAG_JSON fixtures and the direct ``diagnose`` runs in the core
#: lanes; the diagnose-driven fixtures of the DoD stages 1–6 and of the
#: UI session views; the diagnose iterations of the reports wiring; the
#: regen one-scan CLI mode; and, in the agreement lane, the ClinVar
#: reader, the registry test that requires the built ClinVar witness
#: among the built witnesses, and the diagnose-carrying tests whose
#: diagnose run reaches clinvar_channel before the agreement lane.
_CLINVAR_DEPENDENT_TESTS = {
    "test_agreement.py": (
        "test_sources_registry_resolves_the_built_witnesses",
        "test_clinvar_reader_resolves_the_built_channel",
        "test_raising_witness_is_contained_through_diagnose",
        "test_diagnose_carries_the_agreements_lane",
        "test_diagnose_agreements_survive_a_dead_witness",
    ),
    "test_cure_suite.py": (
        "test_the_diagnosis_suite_returns_the_register_and_the_matcher",
        "test_the_diagnosis_readout_is_the_two_field_composite",
    ),
    "test_dod.py": (
        "test_dod_stage1_joint_map_live_stored",
        "test_dod_stage2_agreement_checked",
        "test_dod_stage3_plan_precedes_dispatch",
        "test_dod_stage4_log_equals_plan",
        "test_dod_stage5_measured_direction_and_census",
        "test_dod_stage6_display_reads_chain",
    ),
    "test_one_scan_verdicts.py": (
        "test_cure_verdict_uses_binding_law",
        "test_c_eff_is_the_sealed_functions_own_output",
        "test_absent_channel_speaks_channel_low",
        "test_fold_absent_is_spoken_zero",
        "test_cassette_lot_weight_from_t18_shapes",
        "test_prepared_channel_reads_needs_fold",
        "test_one_scan_block_carries_law_proof_and_sense",
        "test_cure_carries_the_one_scan_verdicts",
        "test_unmapped_organ_face_names_its_absence",
        "test_diagnose_keys_and_structure_rows_are_additive_only",
    ),
    "test_diagnoses.py": (
        "test_pathogenic_variant_links_to_the_register_row_and_rung",
        "test_benign_variant_reads_the_coherence",
        "test_variant_link_carries_the_icd10cm_candidates",
        "test_link_clinvar_streams_the_real_vcf",
        "test_readout_carries_the_numbers",
        "test_readout_coherence_is_the_two_field_composite",
        "test_readout_heal_delta_matches_the_restoration",
        "test_readout_floor_never_zero",
        "test_readout_calibration_is_the_dataset_cohort_where_available",
        "test_readout_declaration_is_honest",
        "test_report_generates_markdown",
    ),
    "test_cli_wiring.py": (
        "test_diagnose_emits_the_scan_the_diagnosis_and_the_plan",
        "test_the_suites_own_hash_covers_the_documents_it_emitted",
    ),
    "test_coherence.py": (
        "test_one_scan_cli_mode",
    ),
    "test_session_views.py": (
        "test_map_route_serves_chain_truth",
        "test_census_and_delta_routes",
        "test_the_watch_rows_carry_the_working_verdicts",
        "test_the_routes_render_no_mechanism",
    ),
    # The nanobots telemetry diagnostics test (Stage 1 mop-up): its
    # code path is telemetry.telemetry -> _diagnostics ->
    # phibed.diagnoses.readout.build_readout -> diagnosis_readout ->
    # clinvar_channel -> _iter_clinvar, which raises FileNotFoundError
    # on the absent clinvar file; _diagnostics swallows that OSError
    # and returns [], so the diagnostics carry no ICD-10 chapters
    # while the corpus stands absent (verified directly in the
    # mop-up piece: build_readout() raises FileNotFoundError naming
    # datasets/genomes/clinvar.vcf.gz).
    "test_telemetry.py": (
        "test_the_diagnostics_carry_the_icd10_chapters",
    ),
}


#: The tests, by file, whose own code path opens the sealed master
#: ``wave/PHI_ONE_MASTER.wav`` (see the spoken-absence block above).
#: Named per test, from the code and the runs: the Q1 tests whose
#: runner rows, budget receipts, verdict codes and result artifact
#: bind to the master (Q1's conversions test is NOT named — its
#: standing is the Q1_BUD_03 table-vs-run hash, a stale expectation
#: at another root); every failing Q2 and Q3 test (each one's first
#: failure line is the master's FileNotFoundError — the lanes' rows
#: all drive the master-bound faces); the three Q4 tests that open
#: the master directly (Q4's qms census, receipt-chain face and
#: cyber grammar tests are NOT named — they stand at the kinds
#: Review 1 recorded for them); the UI bridge's session-fixture test;
#: and the proving lane's four session-fixture tests. NOT named:
#: ``test_proving.py::test_battery`` — its assertion set binds all
#: eight F tests, including F3, whose ``healing_transmission``
#: absence is another root, already spoken in that battery's own
#: form; naming it here would misstate that root as this one.
_MASTER_WAV_DEPENDENT_TESTS = {
    "test_q1_corporate.py": (
        "test_q1_every_row_carries_the_three_verdict_codes",
        "test_q1_all_five_hundred_rows_pass_against_the_real_artifacts",
        "test_q1_budget_receipts_are_sealed_and_master_bound",
        "test_q1_the_result_json_is_written_by_the_runner",
    ),
    "test_q2_medical_corporate.py": (
        "test_q2_carries_two_hundred_converted_tests",
        "test_q2_every_row_asserts_a_phi_conversion_explicitly",
        "test_q2_no_conventional_zero_assertion",
        "test_q2_every_row_carries_the_three_verdict_codes",
        "test_q2_all_two_hundred_rows_pass_against_the_real_artifacts",
        "test_q2_the_lane_rows_drive_the_real_device_battery",
        "test_q2_the_support_lane_drives_patient_warmer",
        "test_q2_the_imaging_lane_drives_xray",
        "test_q2_the_census_roster_discipline",
        "test_q2_the_device_battery_parity",
        "test_q2_the_field_coherence_ladder",
        "test_q2_the_refusal_verdict_discipline",
        "test_q2_the_result_json_is_written_by_the_runner",
        "test_q2_every_cited_clause_is_in_the_verified_register",
        "test_q2_conversions_md_agrees_with_the_code",
        "test_q2_the_register_table_matches_the_module",
    ),
    "test_q3_medical_standards.py": (
        "test_q3_carries_fifty_converted_tests",
        "test_q3_every_row_asserts_a_phi_conversion_explicitly",
        "test_q3_no_conventional_zero_assertion",
        "test_q3_every_row_carries_the_three_verdict_codes",
        "test_q3_all_fifty_rows_pass_against_the_real_artifacts",
        "test_q3_iec_60601_2xx_particulars_drive_the_real_field_faces",
        "test_q3_iso_qms_risk_clauses_drive_the_real_qms_faces",
        "test_q3_software_usability_cyber_clauses_drive_the_real_faces",
        "test_q3_fda_eu_regulatory_clauses_drive_the_real_regulatory_faces",
        "test_q3_standards_xref_discipline_maps_clauses_to_artifacts",
        "test_q3_the_result_json_is_written_by_the_runner",
        "test_q3_every_cited_clause_is_in_the_verified_register",
        "test_q3_conversions_md_agrees_with_the_code",
        "test_q3_the_register_table_matches_the_module",
    ),
    "test_q4_fda.py": (
        "test_q4_every_row_carries_the_three_verdict_codes",
        "test_q4_all_eight_rows_pass_against_the_real_artifacts",
        "test_q4_the_result_json_is_written_by_the_runner",
    ),
    "test_bridge.py": (
        "test_session_then_stats_same_session",
    ),
    "test_proving.py": (
        "test_c_equality",
        "test_refusal_is_surfaced_in_the_session_panel",
        "test_chain",
        "test_ledger_report",
    ),
}


#: The tests, by file, whose own code path stands on the REAL
#: ``healing_transmission.py`` grammar (see the spoken-absence block
#: above). Named per test, from the code: the nanoid air test asserts
#: the packet's ``transmission_stages`` piece equals
#: ``EigenstateClient().stages`` — both read the grammar's
#: ``TransmissionStage`` values, and with the grammar absent the
#: packet carries no such piece (``p.get("transmission_stages")``
#: is None against ``client.stages == []``). NOT named: the other
#: nanoid air tests — their assertions run on the packet's carried
#: fields (hash, transport, address, directive) and pass with the
#: grammar absent, before and after; and ``test_proving.py``'s
#: ``test_battery``, which binds this root together with the master
#: WAV root and is spoken in its own multi-root form above.
_HEALING_TRANSMISSION_DEPENDENT_TESTS = {
    "test_nanoid_air.py": (
        "test_instruction_packet_rides_the_eigenstate_grammar",
    ),
}


#: The tests, by file, whose own code path consults the real corpus map
#: at ``graphify-out/graph.json`` (see the spoken-absence block above).
#: Named per test, from the code: the required-matrix assertions, the
#: parametrized bound-pair regression net (14 pairs), the negative
#: controls, and the audit face on the real graph all load
#: DEFAULT_GRAPH; ``test_bad_locators_are_caller_errors_not_graph_truth``
#: is named because its assertions require the real map's counts
#: (n_nodes >= 6000, n_edges >= 15000) to stand behind its bad_request
#: verdicts. NOT named: the partition test (no graph load), the
#: graph-error contract tests (synthetic tmp_path maps and hostile
#: locators), the matcher/loader-refresh, binary, and TOCTOU tests
#: (synthetic maps), and the DEFAULT_GRAPH anchor test (path shape
#: only) — all run and pass on carried data, before and after.
_GRAPH_DEPENDENT_TESTS = {
    "test_connectivity.py": (
        "test_every_required_edge_exists_in_graph",
        "test_known_bound_pairs_still_bind",
        "test_negative_controls_are_spoken_absent",
        "test_audit_face_on_the_real_graph",
        "test_bad_locators_are_caller_errors_not_graph_truth",
    ),
}


#: The tests, by file, whose own code path reads the atlas overlay's
#: live stores (see the spoken-absence block above), mapped to the
#: store(s) each one stands on. Named per test, from the code: the
#: position-source and roster-state tests read the freshest roster
#: store file directly; the known-structure anchor test indexes
#: ``overlay["nanobots"][0]``, a row only a carried roster supplies;
#: the readings test asserts the freshest session-map store file
#: itself; and the real-number reading test needs BOTH stores (a
#: roster row whose structure carries a session map's rung_coherence).
#: NOT named: the other twelve tests in the file — the verdict-count,
#: anchor-loop, unmapped-structure (provided rows), missing-reading,
#: determinism, sha, artefact, freshness (provided rows), no-clock,
#: UI-shape and plate-anchor tests — all run and pass on carried data
#: with the stores absent, before and after.
_ATLAS_STORE_DEPENDENT_TESTS = {
    "test_nanobot_overlay.py": {
        "test_the_position_source_is_the_real_roster_store": ("roster",),
        "test_every_nanobots_state_is_the_roster_rows_own": ("roster",),
        "test_a_known_structure_maps_to_its_bounds_centre": ("roster",),
        "test_readings_are_the_freshest_session_maps_own": ("session-map",),
        "test_at_least_one_reading_is_a_real_number": ("roster",
                                                       "session-map"),
    },
}


#: The tests, by file, whose own code path stands on the agreement
#: lane's mitdb / fracatlas witnesses (see the spoken-absence block
#: above), mapped to the witness(es) each one stands on. Named per
#: test, from the code: every ``check_finding`` case pinned to source
#: "mitdb" (metric rmssd_ms) or "fracatlas" (metric edge_density),
#: the two witness-spiking tests (they read ``agr.SOURCES["mitdb"]``
#: itself), and the registry test, whose assertions require the built
#: mitdb and fracatlas witnesses among the built witnesses (it is
#: also named in the clinvar table — its clinvar absence is spoken
#: by that block; this table speaks its mitdb/fracatlas absence).
#: NOT named: ``test_unknown_source_is_spoken_never_invented``,
#: ``test_absent_or_malformed_C_is_unknown_spoken``,
#: ``test_uncoupled_source_has_no_predicted_side`` and
#: ``test_cache_namespace_keeps_metrics_apart`` — each passes on
#: carried data with the witnesses absent, before and after; and the
#: diagnose-carrying agreement tests, which stand on the clinvar
#: root (their diagnose run reaches clinvar_channel before the
#: agreement lane) and are named in the clinvar table only.
_WITNESS_DEPENDENT_TESTS = {
    "test_agreement.py": {
        "test_finding_agrees_with_conventional_read": ("mitdb",),
        "test_disagreement_downgrades_to_uncertain_spoken": ("fracatlas",),
        "test_every_result_carries_the_core_shape_and_a_verdict": ("mitdb",),
        "test_unavailable_witness_reads_unknown_spoken": ("mitdb",),
        "test_missing_cohort_mean_reads_unknown_spoken": ("mitdb",),
        "test_value_at_the_cohort_mean_has_no_side": ("mitdb",),
        "test_C_at_the_coupled_baseline_has_no_side": ("mitdb",),
        "test_C_below_the_deep_floor_is_unfloorable": ("mitdb",),
        "test_high_C_above_baseline_predicts_like_the_coupling_direction":
            ("mitdb",),
        "test_opposite_direction_lane_flips_the_prediction": ("fracatlas",),
        "test_floor_C_is_a_lawful_reading_that_proceeds": ("mitdb",),
        "test_expected_direction_declared_absent_or_malformed": ("mitdb",),
        "test_sources_registry_resolves_the_built_witnesses": ("mitdb",
                                                               "fracatlas"),
    },
}


#: The tests, by file, whose own code path ends in an end-to-end
#: ``verify_chain`` over the campaign chain's ES256 receipts and so
#: stands on the field trust root (see the spoken ENVIRONMENT block
#: above). Named per test, from the code: the d7 deferrals lane's
#: labelling test closes with ``verify_chain(CHAIN_PATH)`` over
#: ``receipts/PHI_BED_CHAIN.jsonl`` and asserts the chain verifies
#: end-to-end; on a desk without the trust root every ES256 receipt's
#: signature check speaks "field trust root unavailable", so the
#: test's standing there is ENVIRONMENT, spoken — not a failure of
#: the chain's own hash/seq/genesis checks, which verify as they
#: stand.
_TRUST_ROOT_DEPENDENT_TESTS = {
    "test_d7_deferrals.py": (
        "test_the_campaign_chain_conventions_are_labelled",
    ),
    # The P0 CLI battery test (Stage 1 mop-up, named from its code):
    # every leg of ``test_battery_gains_corporate_devices_and_device``
    # ends in the same end-to-end verify — ``battery --corporate``'s
    # A22 row (``A22_receipt_chain_verifies`` in
    # battery/corporate_battery.py), and the ``--devices`` /
    # ``--device`` legs' ``chain_record`` check (battery/corporate/
    # devices/_device_battery.py) — each calling ``verify_chain``
    # over ``receipts/PHI_BED_CHAIN.jsonl``. On this desk that verify
    # stands ok=False SOLELY on the signature check: every one of its
    # errors is ``signature`` — "field trust root unavailable" — with
    # genesis_ok=True and no hash, prev_hash, seq, or genesis failure
    # (verified directly in the mop-up piece; each device battery
    # likewise fails on its chain_record check alone). The test
    # therefore stands on this same ENVIRONMENT root, spoken here —
    # not on the master WAV: the chain_record and A22 calls pass no
    # expected input hash, so no WAV binding is checked on this path.
    "test_p0_cli_surface.py": (
        "test_battery_gains_corporate_devices_and_device",
    ),
}
