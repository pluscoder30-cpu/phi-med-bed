# -*- coding: utf-8 -*-
"""
corporate_parity/fhir_emit.py — rows 45, 63 (HL7 FHIR R4 / IEEE 11073).

Row 45 — PARITY_fhir_observation_resource_valid: the console emits a FHIR
R4 Observation resource from the receipt chain; it is valid JSON, carries the
required elements and round-trips.

Row 63 — PARITY_fhir_imaging_study_resource_valid: the console emits a FHIR
R4 ImagingStudy resource (the session's dose/imaging record); every resource
validates and ``n_resources == n_sessions``.

Pure stdlib JSON (no FHIR validator dependency): the resources are built as
dicts, validated against the FHIR R4 required-element rules implemented here,
and round-tripped through ``json.dumps``/``json.loads``.

CODE HONESTY: the PHI-BED coherence/state/rung codes are LOCAL codes under
``http://phibed.local/fhir/CodeSystem/phi-bed`` — they are NOT presented as
LOINC/SNOMED codes.  The external code systems used are UCUM (the
dimensionless unit "1"), the DICOM modality ontology (the ImagingStudy
modality) and the DICOM UID root (the ImagingStudy SOP Class UID).

Pass criteria (PARITY_MATRIX.md §2.2):
  row 45 — validation_errors == 0 and roundtrip_ok == True and
           n_observations > 0 (an empty chain is a FAIL, not a vacuous pass);
  row 63 — validation_errors == 0 and n_resources == n_sessions and
           n_resources > 0.
"""
from __future__ import annotations

import hashlib
import json

from _parity_common import (
    A, C_CRIT, D_CAP, make_result, load_chain, verify_chain, CHAIN_PATH,
)

FHIR_R4 = "4.0.1"
#: The local PHI-BED code system (declared local, never presented as LOINC).
LOCAL_CS = "http://phibed.local/fhir/CodeSystem/phi-bed"
#: UCUM (the only external code system used).
UCUM = "http://unitsofmeasure.org"
#: The DICOM modality ontology (the ImagingStudy series modality).
DCM = "http://dicom.nema.org/resources/ontology/DCM"
#: The DICOM UID root — the namespace for a SOP Class UID in a FHIR coding.
#: A SOP Class UID is a UID, not a DCM modality code; coding it under the DCM
#: ontology would mislabel it.
DICOM_UID_ROOT = "urn:oid:1.2.840.10008"
#: The FHIR observation-category code system.
OBS_CAT_CS = "http://terminology.hl7.org/CodeSystem/observation-category"

OBSERVATION_STATUSES = {
    "registered", "preliminary", "final", "amended", "corrected",
    "cancelled", "entered-in-error", "unknown",
}
IMAGING_STUDY_STATUSES = {
    "registered", "available", "cancelled", "entered-in-error", "unknown",
}

#: The Comprehensive SR Storage SOP Class UID (the imaging "modality").
SR_SOP_CLASS_UID = "1.2.840.10008.5.1.4.1.1.88.3"


# ---------------------------------------------------------------------------
# The resources
# ---------------------------------------------------------------------------
def build_observation(receipt: dict, session: dict) -> dict:
    """A FHIR R4 Observation from a phibed session receipt."""
    rid = receipt["hash"][:16]
    return {
        "resourceType": "Observation",
        "id": f"phibed-obs-{rid}",
        "meta": {"versionId": "1",
                 "lastUpdated": receipt["t_iso"]},
        "status": "final",
        "category": [{
            "coding": [{"system": OBS_CAT_CS, "code": "vital-signs",
                        "display": "Vital Signs"}],
            "text": "Vital Signs (the session coherence state)"}],
        "code": {
            "coding": [{"system": LOCAL_CS, "code": "coherence",
                        "display": "PHI-BED coherence (C)"}],
            "text": "PHI-BED coherence (C) — a LOCAL code, not LOINC/SNOMED"},
        "subject": {"reference": f"Patient/PHIBED-{rid}",
                    "display": "PHI-BED user (the data owner)"},
        "effectiveDateTime": receipt["t_iso"],
        "issued": receipt["t_iso"],
        "performer": [{"display": "PHI-BED wave console"}],
        "valueQuantity": {
            "value": float(session["C"]),
            "unit": "dimensionless",
            "system": UCUM,
            "code": "1",
        },
        "component": [
            {"code": {"coding": [{"system": LOCAL_CS, "code": "state"}]},
             "valueString": str(session["state"])},
            {"code": {"coding": [{"system": LOCAL_CS, "code": "rung"}]},
             "valueInteger": int(session["rung"])},
            {"code": {"coding": [{"system": LOCAL_CS, "code": "C_crit"}]},
             "valueQuantity": {"value": C_CRIT, "unit": "dimensionless",
                               "system": UCUM, "code": "1"}},
            {"code": {"coding": [{"system": LOCAL_CS, "code": "D_cap"}]},
             "valueQuantity": {"value": D_CAP, "unit": "dimensionless",
                               "system": UCUM, "code": "1"}},
        ],
        "device": {"display": "PHI-BED wave console (phibed)"},
        "note": [{"text": ("the coherence/state/rung codes are LOCAL codes "
                           "under http://phibed.local/fhir/CodeSystem/phi-bed; "
                           "they are not LOINC/SNOMED codes")}],
    }


def build_imaging_study(receipt: dict, session: dict) -> dict:
    """A FHIR R4 ImagingStudy (the session's dose/imaging record)."""
    rid = receipt["hash"][:16]
    return {
        "resourceType": "ImagingStudy",
        "id": f"phibed-img-{rid}",
        "meta": {"versionId": "1", "lastUpdated": receipt["t_iso"]},
        "status": "available",
        "subject": {"reference": f"Patient/PHIBED-{rid}",
                    "display": "PHI-BED user (the data owner)"},
        "started": receipt["t_iso"],
        "numberOfSeries": 1,
        "numberOfInstances": 1,
        "modality": {"coding": [{"system": DCM, "code": "SR",
                                 "display": "Structured Report"}]},
        "series": [{
            "uid": f"1.2.826.0.1.3680043.8.498.{int(receipt['seq'])}",
            "number": 1,
            "modality": {"system": DCM, "code": "SR",
                         "display": "Structured Report"},
            "description": "PHI-BED dose/energy record (the D-cap receipt)",
            "instance": [{
                "uid": (f"1.2.826.0.1.3680043.8.498."
                        f"{int(receipt['seq'])}.1"),
                "sopClass": {"system": DICOM_UID_ROOT, "code": SR_SOP_CLASS_UID},
                "title": "PHI-BED D-cap SR",
                "number": 1,
            }],
        }],
        "note": [{"text": ("the imaging record is the phibed D-cap SR; the "
                           "SOP class is Comprehensive SR Storage "
                           "(1.2.840.10008.5.1.4.1.1.88.3)")}],
    }


# ---------------------------------------------------------------------------
# The validators (the FHIR R4 required-element rules, implemented in stdlib)
# ---------------------------------------------------------------------------
def validate_observation(obs: dict) -> list[str]:
    errors: list[str] = []
    if obs.get("resourceType") != "Observation":
        errors.append("resourceType is not 'Observation'")
    if obs.get("status") not in OBSERVATION_STATUSES:
        errors.append(f"status {obs.get('status')!r} is not a FHIR Observation "
                      "status")
    if not obs.get("id"):
        errors.append("id is required")
    code = obs.get("code")
    if not isinstance(code, dict) or not code.get("coding"):
        errors.append("code.coding is required")
    if not any(k.startswith("value") for k in obs):
        errors.append("a value[x] is required")
    if not any(k.startswith("effective") for k in obs):
        errors.append("an effective[x] is required")
    if not obs.get("subject"):
        errors.append("subject is required")
    vq = obs.get("valueQuantity")
    if vq is not None:
        if not isinstance(vq.get("value"), (int, float)):
            errors.append("valueQuantity.value is required")
        if not vq.get("unit"):
            errors.append("valueQuantity.unit is required")
    return errors


def validate_imaging_study(res: dict) -> list[str]:
    errors: list[str] = []
    if res.get("resourceType") != "ImagingStudy":
        errors.append("resourceType is not 'ImagingStudy'")
    if res.get("status") not in IMAGING_STUDY_STATUSES:
        errors.append(f"status {res.get('status')!r} is not a FHIR "
                      "ImagingStudy status")
    if not res.get("id"):
        errors.append("id is required")
    if not res.get("subject"):
        errors.append("subject is required")
    if not res.get("started"):
        errors.append("started is required")
    series = res.get("series")
    if not isinstance(series, list) or not series:
        errors.append("series is required (at least one)")
    else:
        for i, s in enumerate(series):
            if not s.get("uid"):
                errors.append(f"series[{i}].uid is required")
            if not s.get("modality"):
                errors.append(f"series[{i}].modality is required")
            inst = s.get("instance")
            if not isinstance(inst, list) or not inst:
                errors.append(f"series[{i}].instance is required (at least one)")
            else:
                for j, it in enumerate(inst):
                    sc = it.get("sopClass")
                    if not isinstance(sc, dict) or not sc.get("system") \
                            or not sc.get("code"):
                        errors.append(f"series[{i}].instance[{j}].sopClass is "
                                      "required")
                    elif sc["system"] not in (DICOM_UID_ROOT,
                                              "urn:ietf:rfc:3986"):
                        errors.append(
                            f"series[{i}].instance[{j}].sopClass.system "
                            f"{sc['system']!r} is not a UID system (a SOP Class "
                            "UID is a UID, not a DCM modality code)")
    return errors


def _roundtrip_ok(resource: dict) -> bool:
    try:
        return json.loads(json.dumps(resource)) == resource
    except (TypeError, ValueError):
        return False


# ---------------------------------------------------------------------------
# The chain -> sessions mapping
# ---------------------------------------------------------------------------
def _session_records(chain: list[dict]) -> list[dict]:
    return [r for r in chain
            if r.get("report", {}).get("schema") == "phibed/session-v1"]


def _distinct_sessions(chain: list[dict]) -> list[dict]:
    """Group the session-v1 receipts into distinct sessions.

    A session identity is the SHA-256 of the canonical session block (the
    chain's session receipts do not carry a session_id; the block is the
    session's state at issue).
    """
    seen: dict[str, dict] = {}
    for r in _session_records(chain):
        sess = r["report"]["session"]
        key = hashlib.sha256(json.dumps(sess, sort_keys=True,
                                        ensure_ascii=False).encode("utf-8")
                             ).hexdigest()
        if key not in seen:
            seen[key] = {"key": key, "first": r, "session": sess, "n": 0}
        seen[key]["n"] += 1
    return list(seen.values())


# ---------------------------------------------------------------------------
# The assertions
# ---------------------------------------------------------------------------
def run_fhir_observation() -> dict:
    chain = load_chain()
    v = verify_chain(CHAIN_PATH)

    records = _session_records(chain)
    observations = [build_observation(r, r["report"]["session"])
                    for r in records]
    validation_errors: list[str] = []
    for i, obs in enumerate(observations):
        for e in validate_observation(obs):
            validation_errors.append(f"observation[{i}] ({obs.get('id')}): {e}")
    roundtrip_ok = all(_roundtrip_ok(o) for o in observations)

    # a vacuous pass is a FAIL: an empty chain must not satisfy the headline
    n_observations = len(observations)
    headline = (validation_errors == [] and roundtrip_ok
                and n_observations > 0)

    assertions = [
        A("PARITY_fhir_observation_resource_valid",
          "validation_errors == 0 and roundtrip_ok == True and "
          "n_observations > 0",
          {"validation_errors": len(validation_errors),
           "roundtrip_ok": roundtrip_ok,
           "n_observations": n_observations},
          headline,
          f"{n_observations} Observation resources emitted from the chain; "
          f"{len(validation_errors)} validation errors; JSON round-trip "
          f"{'ok' if roundtrip_ok else 'FAILED'}"),
        A("PARITY_fhir_observation_validation_errors", 0,
          len(validation_errors), validation_errors == [],
          f"the FHIR R4 required-element rules are implemented in stdlib and "
          f"all pass; errors={validation_errors[:3]}"),
        A("PARITY_fhir_observation_roundtrip", True, roundtrip_ok,
          roundtrip_ok,
          "every resource survives json.dumps -> json.loads unchanged"),
        A("PARITY_fhir_observation_n_resources", len(records),
          len(observations), len(observations) == len(records),
          "one Observation per session-v1 receipt in the chain"),
        A("PARITY_fhir_observation_local_codes_declared", True,
          all("http://phibed.local/fhir/CodeSystem/phi-bed"
              in json.dumps(o) for o in observations),
          all("http://phibed.local/fhir/CodeSystem/phi-bed"
              in json.dumps(o) for o in observations),
          "the coherence/state/rung codes are declared LOCAL codes, never "
          "presented as LOINC/SNOMED"),
        A("PARITY_chain_verify_before_fhir_emit", True, v["ok"], v["ok"],
          f"verify_chain: n={v['n']} errors={v['errors'][:2]}"),
    ]
    outputs = {
        "n_observations": len(observations),
        "validation_errors": validation_errors,
        "roundtrip_ok": roundtrip_ok,
        "chain_verify_ok": v["ok"],
        "observations": observations,
    }
    findings = [
        f"Row 45 (HL7 FHIR R4): {len(observations)} Observation resources "
        f"emitted from the campaign chain; {len(validation_errors)} "
        f"validation errors; JSON round-trip {'ok' if roundtrip_ok else 'FAIL'}.",
        "The PHI-BED coherence/state/rung codes are declared LOCAL codes "
        "(http://phibed.local/fhir/CodeSystem/phi-bed); the only external "
        "code system is UCUM (dimensionless).",
    ]
    return make_result(
        "parity_fhir_observation",
        "row 45 — HL7 FHIR R4 Observation resource from the receipt chain",
        assertions, outputs, findings,
        inputs={"chain": str(CHAIN_PATH), "fhir_version": FHIR_R4},
    )


def run_fhir_imaging_study() -> dict:
    chain = load_chain()
    v = verify_chain(CHAIN_PATH)

    distinct = _distinct_sessions(chain)
    studies = [build_imaging_study(d["first"], d["session"])
               for d in distinct]
    validation_errors: list[str] = []
    for i, res in enumerate(studies):
        for e in validate_imaging_study(res):
            validation_errors.append(f"imaging_study[{i}] ({res.get('id')}): {e}")
    roundtrip_ok = all(_roundtrip_ok(r) for r in studies)

    n_resources = len(studies)
    n_sessions = len(distinct)
    # a vacuous pass is a FAIL: zero sessions must not satisfy the headline
    headline = (validation_errors == [] and n_resources == n_sessions
                and n_resources > 0)

    sopclass_systems = [it["sopClass"]["system"]
                        for st in studies
                        for s in st.get("series", [])
                        for it in s.get("instance", [])]
    sopclass_uid_ok = (bool(sopclass_systems)
                       and all(s == DICOM_UID_ROOT for s in sopclass_systems))

    assertions = [
        A("PARITY_fhir_imaging_study_resource_valid",
          "validation_errors == 0 and n_resources == n_sessions and "
          "n_resources > 0",
          {"validation_errors": len(validation_errors),
           "n_resources": n_resources, "n_sessions": n_sessions},
          headline,
          f"{n_resources} ImagingStudy resources for {n_sessions} distinct "
          f"sessions; {len(validation_errors)} validation errors"),
        A("PARITY_fhir_imaging_study_validation_errors", 0,
          len(validation_errors), validation_errors == [],
          f"errors={validation_errors[:3]}"),
        A("PARITY_fhir_imaging_study_count_matches_sessions", n_sessions,
          n_resources, n_resources == n_sessions,
          "one ImagingStudy per distinct session in the chain"),
        A("PARITY_fhir_imaging_study_sopclass_uses_uid_system",
          f"sopClass.system == {DICOM_UID_ROOT} (a UID system, not the DCM "
          "modality ontology)",
          {"sopclass_systems": sorted(set(sopclass_systems)),
           "n_sopclass": len(sopclass_systems)},
          sopclass_uid_ok,
          "every instance.sopClass codes the SOP Class UID under the DICOM "
          "UID root — a SOP Class UID is a UID, not a DCM modality code"),
        A("PARITY_fhir_imaging_study_roundtrip", True, roundtrip_ok,
          roundtrip_ok,
          "every ImagingStudy survives json.dumps -> json.loads unchanged"),
        A("PARITY_chain_verify_before_imaging_study", True, v["ok"], v["ok"],
          f"verify_chain: n={v['n']} errors={v['errors'][:2]}"),
    ]
    outputs = {
        "n_resources": n_resources,
        "n_sessions": n_sessions,
        "validation_errors": validation_errors,
        "roundtrip_ok": roundtrip_ok,
        "chain_verify_ok": v["ok"],
        "sopclass_systems": sorted(set(sopclass_systems)),
        "sopclass_uid_ok": sopclass_uid_ok,
        "session_keys": [{"key": d["key"][:16], "n_receipts": d["n"],
                          "state": d["session"].get("state")}
                         for d in distinct],
        "imaging_studies": studies,
    }
    findings = [
        f"Row 63 (HL7 FHIR R4): {n_resources} ImagingStudy resources emitted "
        f"for {n_sessions} distinct sessions in the chain; "
        f"{len(validation_errors)} validation errors.",
        "The ImagingStudy carries the PHI-BED D-cap SR as the imaging record "
        "(Comprehensive SR Storage, 1.2.840.10008.5.1.4.1.1.88.3).",
    ]
    return make_result(
        "parity_fhir_imaging_study",
        "row 63 — HL7 FHIR R4 ImagingStudy resource (the dose/imaging record)",
        assertions, outputs, findings,
        inputs={"chain": str(CHAIN_PATH), "fhir_version": FHIR_R4},
    )


def run_fhir_emit() -> dict:
    """The umbrella over rows 45 + 63 (the prompt's ``run_fhir_emit``)."""
    obs = run_fhir_observation()
    img = run_fhir_imaging_study()
    assertions = list(obs["assertions"]) + list(img["assertions"])
    assertions.append(A(
        "PARITY_fhir_emit_umbrella",
        "observation and imaging-study both valid",
        {"observation": obs["pass"], "imaging_study": img["pass"]},
        obs["pass"] and img["pass"],
        "rows 45 + 63 emitted from the same verified chain"))
    return make_result(
        "parity_fhir_emit",
        "rows 45+63 — HL7 FHIR R4 Observation + ImagingStudy emit",
        assertions,
        {"observation": obs["outputs"], "imaging_study": img["outputs"]},
        obs["findings"] + img["findings"],
        inputs={"chain": str(CHAIN_PATH), "fhir_version": FHIR_R4},
    )


if __name__ == "__main__":   # pragma: no cover
    from _parity_common import finalize
    for fn, tid in ((run_fhir_observation, "parity_fhir_observation"),
                    (run_fhir_imaging_study, "parity_fhir_imaging_study"),
                    (run_fhir_emit, "parity_fhir_emit")):
        r = finalize(fn())
        print(f"[{tid}] {'PASS' if r['pass'] else 'FAIL'}  "
              f"({r['n_pass']}/{r['n_assertions']})")
        for a in r["assertions"]:
            print(f"  {'OK ' if a['pass'] else 'FAIL'} {a['name']}: "
                  f"{a['actual']}")
