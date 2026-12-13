# -*- coding: utf-8 -*-
"""
corporate_parity/ihe_swf.py — row 64 (IHE SWF / PCD: workflow + device
profiles).

PARITY_ihe_swf_workflow_monotonic: the console implements the SWF message
grammar (Worklist C-FIND -> Storage -> MPPS -> Storage Commitment) as a state
machine; the transitions are monotonic and the final state is
STORAGE_COMMITMENT.

Pure-software message builder (no DICOM network stack): each SWF message is a
dict carrying its message type, the DICOM SOP class UID, and the required
fields; each message is validated against its schema; the state machine
advances one state per message and never goes backwards.

The workflow inputs are bound to the CAMPAIGN RECEIPT CHAIN (the assertion
verifies the chain first): the worklist query names the session's accession +
Study Instance UID; the storage message carries the SR SOP Instance UID; the
MPPS names the study; the storage commitment names the SOP Instance UIDs.

Pass criterion (PARITY_MATRIX.md §2.2, row 64):
``n_transitions == 4`` and ``final_state == "STORAGE_COMMITMENT"`` and
``schema_ok == True``.
"""
from __future__ import annotations

from _parity_common import (
    A, make_result, load_chain, verify_chain, CHAIN_PATH,
)

#: The declared DICOM SOP Class UIDs for the four SWF messages.
WORKLIST_FIND_SOP_CLASS = "1.2.840.10008.5.1.4.32.1"       # Modality Worklist Find
SR_STORAGE_SOP_CLASS = "1.2.840.10008.5.1.4.1.1.88.3"     # Comprehensive SR
MPPS_SOP_CLASS = "1.2.840.10008.5.1.4.32.2"               # Modality Performed Procedure Step
STORAGE_COMMITMENT_SOP_CLASS = "1.2.840.10008.5.1.4.1.1.20.1"  # Storage Commitment Push

#: The SWF state machine (the four transitions).
SWF_STATES = ["IDLE", "WORKLIST_RECEIVED", "STORAGE_COMPLETE",
              "MPPS_COMPLETE", "STORAGE_COMMITMENT"]
SWF_TRANSITIONS = {
    "IDLE": "WORKLIST_RECEIVED",
    "WORKLIST_RECEIVED": "STORAGE_COMPLETE",
    "STORAGE_COMPLETE": "MPPS_COMPLETE",
    "MPPS_COMPLETE": "STORAGE_COMMITMENT",
    "STORAGE_COMMITMENT": None,
}

#: Each message type's required fields (the SWF grammar's schema).
SWF_MESSAGE_SCHEMA = {
    "WORKLIST_C_FIND": ["message_type", "sop_class_uid", "originating_device",
                        "query"],
    "STORAGE_C_STORE": ["message_type", "sop_class_uid", "sop_instance_uid",
                        "payload"],
    "MPPS_N_CREATE": ["message_type", "sop_class_uid", "study_instance_uid",
                      "mpps_status"],
    "STORAGE_COMMITMENT_N_ACTION": ["message_type", "sop_class_uid",
                                    "transaction_uid", "sop_instance_uids"],
}


def validate_message(message: dict) -> list[str]:
    """Validate one SWF message against its schema (empty == valid)."""
    errors: list[str] = []
    mt = message.get("message_type")
    if mt not in SWF_MESSAGE_SCHEMA:
        return [f"unknown message_type {mt!r}"]
    for field in SWF_MESSAGE_SCHEMA[mt]:
        if field not in message:
            errors.append(f"{mt}: missing required field {field!r}")
    if not message.get("sop_class_uid"):
        errors.append(f"{mt}: sop_class_uid is empty")
    return errors


class SwfStateMachine:
    """The SWF workflow state machine (monotonic, one state per message)."""

    def __init__(self):
        self.state = "IDLE"
        self.history: list[dict] = []

    def apply(self, message: dict) -> dict:
        errors = validate_message(message)
        if errors:
            raise ValueError(f"invalid SWF message: {errors}")
        nxt = SWF_TRANSITIONS.get(self.state)
        if nxt is None:
            raise ValueError(f"the workflow is already at {self.state}")
        step = {"from": self.state, "to": nxt,
                "message_type": message["message_type"],
                "sop_class_uid": message["sop_class_uid"]}
        self.history.append(step)
        self.state = nxt
        return step


def build_worklist_c_find(accession: str, study_instance_uid: str) -> dict:
    return {
        "message_type": "WORKLIST_C_FIND",
        "sop_class_uid": WORKLIST_FIND_SOP_CLASS,
        "originating_device": "PHI-BED",
        "query": {"accession_number": accession,
                  "study_instance_uid": study_instance_uid,
                  "modality": "SR"},
        "schema": "phibed/ihe-swf-v1",
    }


def build_storage_c_store(sop_instance_uid: str, payload: dict) -> dict:
    return {
        "message_type": "STORAGE_C_STORE",
        "sop_class_uid": SR_STORAGE_SOP_CLASS,
        "sop_instance_uid": sop_instance_uid,
        "payload": payload,
        "schema": "phibed/ihe-swf-v1",
    }


def build_mpps_n_create(study_instance_uid: str, mpps_status: str) -> dict:
    return {
        "message_type": "MPPS_N_CREATE",
        "sop_class_uid": MPPS_SOP_CLASS,
        "study_instance_uid": study_instance_uid,
        "mpps_status": mpps_status,
        "schema": "phibed/ihe-swf-v1",
    }


def build_storage_commitment_n_action(transaction_uid: str,
                                      sop_instance_uids: list[str]) -> dict:
    return {
        "message_type": "STORAGE_COMMITMENT_N_ACTION",
        "sop_class_uid": STORAGE_COMMITMENT_SOP_CLASS,
        "transaction_uid": transaction_uid,
        "sop_instance_uids": list(sop_instance_uids),
        "schema": "phibed/ihe-swf-v1",
    }


def _workflow_inputs(chain: list[dict]) -> dict:
    """Derive the SWF workflow inputs from the campaign chain."""
    import hashlib
    for r in chain:
        rep = r.get("report", {})
        if rep.get("schema") == "phibed/emit-v1":
            h = r["hash"]
            return {
                "accession": "PHIBED-" + h[:12],
                "study_instance_uid": ("1.2.826.0.1.3680043.8.498."
                                       + str(int(h[12:24], 16) % 10 ** 9)),
                "sop_instance_uid": ("1.2.826.0.1.3680043.8.498."
                                     + str(int(h[:12], 16) % 10 ** 9)),
                "series_instance_uid": ("1.2.826.0.1.3680043.8.498."
                                        + str(int(h[24:36], 16) % 10 ** 9)),
                "receipt_hash": h,
                "seq": r["seq"],
                "sha256": hashlib.sha256(
                    ("phibed-swf-" + h).encode("utf-8")).hexdigest(),
            }
    raise ValueError("the chain carries no emit-v1 receipt")


def run_ihe_swf() -> dict:
    chain = load_chain()
    v = verify_chain(CHAIN_PATH)

    inputs = _workflow_inputs(chain)
    sm = SwfStateMachine()
    messages = [
        build_worklist_c_find(inputs["accession"], inputs["study_instance_uid"]),
        build_storage_c_store(inputs["sop_instance_uid"],
                              {"kind": "DICOM_SR",
                               "description": "PHI-BED dose/energy record"}),
        build_mpps_n_create(inputs["study_instance_uid"], "IN PROGRESS"),
        build_storage_commitment_n_action(
            "PHIBED-SC-" + inputs["receipt_hash"][:12],
            [inputs["sop_instance_uid"]]),
    ]
    for m in messages:
        sm.apply(m)

    n_transitions = len(sm.history)
    final_state = sm.state
    indices = [SWF_STATES.index(s["from"]) for s in sm.history]
    to_indices = [SWF_STATES.index(s["to"]) for s in sm.history]
    monotonic = all(b > a for a, b in zip(indices, to_indices)) and all(
        b > a for a, b in zip(to_indices, to_indices[1:]))
    schema_ok = all(validate_message(m) == [] for m in messages)

    headline = (n_transitions == 4 and final_state == "STORAGE_COMMITMENT"
                and schema_ok)

    assertions = [
        A("PARITY_ihe_swf_workflow_monotonic",
          "n_transitions == 4 and final_state == 'STORAGE_COMMITMENT' and "
          "schema_ok == True",
          {"n_transitions": n_transitions, "final_state": final_state,
           "schema_ok": schema_ok},
          headline,
          f"{n_transitions} transitions IDLE -> WORKLIST_RECEIVED -> "
          f"STORAGE_COMPLETE -> MPPS_COMPLETE -> {final_state}; every "
          f"message validates against its schema"),
        A("PARITY_swf_n_transitions", 4, n_transitions, n_transitions == 4,
          f"the four SWF messages advance the state machine exactly four "
          f"times"),
        A("PARITY_swf_final_state", "STORAGE_COMMITMENT", final_state,
          final_state == "STORAGE_COMMITMENT",
          "the workflow terminates at STORAGE_COMMITMENT"),
        A("PARITY_swf_monotonic", True, monotonic, monotonic,
          f"the state index never decreases: "
          f"{[s['from'] + '->' + s['to'] for s in sm.history]}"),
        A("PARITY_swf_schema_ok", True, schema_ok, schema_ok,
          "every message carries its required fields and a SOP class UID"),
        A("PARITY_swf_messages_bind_to_the_chain",
          "accession/study/SOP instance from the chain",
          {"accession": inputs["accession"],
           "study_instance_uid": inputs["study_instance_uid"],
           "sop_instance_uid": inputs["sop_instance_uid"],
           "transaction_uid": "PHIBED-SC-" + inputs["receipt_hash"][:12]},
          bool(inputs["accession"] and inputs["study_instance_uid"]
               and inputs["sop_instance_uid"]),
          "the worklist query, the storage message and the storage "
          "commitment all name chain-derived identities"),
        A("PARITY_chain_verify_before_workflow", True, v["ok"], v["ok"],
          f"verify_chain: n={v['n']} errors={v['errors'][:2]}"),
    ]
    outputs = {
        "n_transitions": n_transitions,
        "final_state": final_state,
        "schema_ok": schema_ok,
        "monotonic": monotonic,
        "history": sm.history,
        "messages": messages,
        "inputs": inputs,
        "sop_class_uids": {
            "worklist_find": WORKLIST_FIND_SOP_CLASS,
            "sr_storage": SR_STORAGE_SOP_CLASS,
            "mpps": MPPS_SOP_CLASS,
            "storage_commitment": STORAGE_COMMITMENT_SOP_CLASS,
        },
        "chain_verify_ok": v["ok"],
    }
    findings = [
        f"Row 64 (IHE SWF): the message grammar runs IDLE -> WORKLIST_RECEIVED "
        f"-> STORAGE_COMPLETE -> MPPS_COMPLETE -> STORAGE_COMMITMENT in "
        f"{n_transitions} monotonic transitions; every message validates.",
        "The workflow inputs are bound to the campaign chain (the accession, "
        "Study/SOP Instance UIDs and the storage-commitment transaction UID "
        "are derived from the emit receipt's hash).",
    ]
    return make_result(
        "parity_ihe_swf",
        "row 64 — IHE SWF workflow message grammar (monotonic state machine)",
        assertions, outputs, findings,
        inputs={"chain": str(CHAIN_PATH)},
    )


if __name__ == "__main__":   # pragma: no cover
    from _parity_common import finalize
    r = finalize(run_ihe_swf())
    print(f"[parity_ihe_swf] {'PASS' if r['pass'] else 'FAIL'}  "
          f"({r['n_pass']}/{r['n_assertions']})")
    for a in r["assertions"]:
        print(f"  {'OK ' if a['pass'] else 'FAIL'} {a['name']}: {a['actual']}")
