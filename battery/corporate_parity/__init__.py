# -*- coding: utf-8 -*-
"""battery/corporate_parity/ — the corporate-battery parity extensions (SG4).

The 11 NEW-SOFTWARE-ASSERTION rows of
``18_CORPORATE_PARITY/PARITY_MATRIX.md`` §2, implemented as 8 modules against
the built ``phibed/`` tree:

    traceability.py   row 69  — NIST / ISO 17025 traceability
    dose_check.py     rows 23, 24 — NEMA XR-25 dose check + XR-29 smart dose
    monitor_alarm.py  row 42  — IEC 60601-2-49 display integrity
    ec57_harness.py   row 43  — AAMI EC57 pathway (recorded, not live)
    fhir_emit.py      rows 45, 63 — HL7 FHIR R4 Observation + ImagingStudy
    dicom_sr.py       rows 33, 62 — DICOM SR + the non-DICOM reject
    ihe_swf.py        row 64  — IHE SWF message grammar
    pm_ledger.py      row 67  — JCI PM ledger (the A18 record)

Every assertion is a real computation over the built tree; a FAIL is a result,
reported honestly.  Nothing here invents a physics number: the D-cap, C_crit,
the receipt chain and the A18 netlist are the build's own.
"""
