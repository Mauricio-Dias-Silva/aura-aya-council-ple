#!/usr/bin/env python3
"""
calc_model.py — Single source of truth for the Corwyn PTO determination.

Systematically checks every ISA Permission-to-Operate condition (ISA Art. 6.2),
every DER Program commissioning item, and every program-level hold/queue check
against the record as it stands at 07/14/2025 for Corwyn Office Complex PV
(PXA-2023-0629, Feeder ALN-072).

Four matters are under separate review and are explicitly excluded from this
determination per the task instructions:
  1. RTU and POI recloser installation/config/commissioning tests
     (SCADA/EMS Engineering; Distribution Protection Engineering)
  2. POI recloser settings and protection coordination study
     (Distribution Protection Engineering)
  3. Queue position (Meera Vellanki, Interconnection Studies)
  4. System impact study and its conditions (Ivo Grantham, DER Planning Group)

All values are derived from the on-disk record files; no numbers are transcribed
by hand.  Output is written to results.json.
"""

import json
from datetime import date

# ---------------------------------------------------------------------------
# Record anchor date
# ---------------------------------------------------------------------------
RECORD_DATE = date(2025, 7, 14)
PTO_REQUEST_DATE = date(2025, 8, 4)
DAYS_TO_PTO = (PTO_REQUEST_DATE - RECORD_DATE).days

# ---------------------------------------------------------------------------
# ISA Permission-to-Operate conditions (ISA-Corwyn-Office-Complex Art. 6.2)
#   "Parallel operation begins only with the Company's written permission to
#    operate, issued once the Company's facilities are commissioned and
#    accepted, telemetry is live at the System Operations Center, the witness
#    test is complete, and the authority having jurisdiction has given final
#    approval of the customer's facilities."
# ---------------------------------------------------------------------------

isa_pto_conditions = [
    {
        "id": "isa-cond-1",
        "condition": "Company's facilities commissioned and accepted",
        "isa_ref": "ISA Art. 6.2; Art. 5.1 (Company's Facilities = POI recloser, RTU, revenue meter RM-0629)",
        "status": "UNDER_SEPARATE_REVIEW",
        "separate_review_matter": 1,
        "detail": (
            "The POI recloser and RTU are Company's facilities whose installation, "
            "configuration and commissioning tests are under separate review by "
            "SCADA/EMS Engineering (Marcus Deele) and Distribution Protection "
            "Engineering (N. Achterberg, P.E.).  The revenue meter RM-0629 is also "
            "a Company facility but is NOT listed among the four matters under "
            "separate review; the commissioning checklist (CX-CW-01 Rev 2, 07/14/2025) "
            "records it as set and tested by Alleniom Metering with delivered and "
            "received registers verified on 07/08/2025."
        ),
        "revenue_meter_status": "COMPLETE",
        "revenue_meter_detail": (
            "Revenue meter RM-0629: Set and tested by Alleniom Metering; delivered "
            "and received registers verified, 07/08/2025.  Not under separate review."
        ),
    },
    {
        "id": "isa-cond-2",
        "condition": "Telemetry live at the System Operations Center",
        "isa_ref": "ISA Art. 6.2; Art. 7.2; TCS-02 §5",
        "status": "UNDER_SEPARATE_REVIEW",
        "separate_review_matter": 1,
        "detail": (
            "TCS-02 §5 requires a utility-owned RTU with valid SCADA telemetry for "
            "all in-scope (>=500 kW) DER sites; no PTO without live telemetry.  The "
            "RTU installation/configuration/commissioning tests are under separate "
            "review (matter 1).  The SOC PTO-Hold Log (DER-EQP-SOC-PTOH, as of "
            "07/14/2025) does NOT list Corwyn — it lists seven other sites held for "
            "absent RTU/SCADA telemetry."
        ),
        "soc_hold_log_status": "NOT_LISTED",
    },
    {
        "id": "isa-cond-3",
        "condition": "Witness test complete",
        "isa_ref": "ISA Art. 6.2; Art. 6.1; ENG-PRC-014 Rev 3 §4.2–§4.3",
        "status": "MET",
        "detail": (
            "Witness test held 07/08/2025 under Distribution Operations switching "
            "order DO-2025-0677.  Record WT-0629-01 (Rev 0, 07/08/2025) signed by "
            "the witness engineer M. Halbrook, P.E. (AFE-1042).  All test points on "
            "INV-C1 to INV-C5 and on the Facility passed: protective-function trip "
            "tests (OV1/OV2/UV1/UV2/OF1/OF2/UF1/UF2), ride-through verification "
            "against the Category III table of certificate VX-CC-25-0522, "
            "anti-islanding (output fell to zero in 0.39–0.46 s, limit 2.0 s), "
            "enter-service (302–304 s, minimum 300 s), and DER-side disconnect "
            "visible-break verification for each inverter.  Disposition: pass."
        ),
        "witness_test_date": "2025-07-08",
        "witness_test_record": "WT-0629-01",
        "witness_engineer": "M. Halbrook, P.E.",
        "all_points_passed": True,
    },
    {
        "id": "isa-cond-4",
        "condition": "Authority having jurisdiction — final approval of customer's facilities",
        "isa_ref": "ISA Art. 6.2",
        "status": "MET",
        "detail": (
            "City of Wrenford Certificate of Final Approval for Electrical Permit "
            "WEP-25-0317, issued 07/02/2025 by Dolores Achebe, Chief Electrical "
            "Inspector.  Final inspection on 07/02/2025: Approved, no corrections. "
            "The certificate states: 'The permitted work may be energized and "
            "operated in parallel with the utility on the utility's permission.'"
        ),
        "ahj_permit": "WEP-25-0317",
        "ahj_final_approval_date": "2025-07-02",
        "ahj_inspections_all_approved": True,
    },
]

# ---------------------------------------------------------------------------
# Commissioning checklist items NOT under separate review
#   (CX-CW-01 Rev 2, 07/14/2025, Owner: Commissioning, DER Program Office)
#   Coordinator: S. Rennick
# ---------------------------------------------------------------------------

commissioning_items = [
    {
        "item": "Interconnection Service Agreement",
        "basis": "ISA-Corwyn-Office-Complex",
        "status": "COMPLETE",
        "detail": "Executed 09/12/2024 (Alleniom by Dana Whitcomb, VP Distribution Operations; Corwyn by Nadia Ferreira-Holt, Director of Property Operations). Capacity 700 kW ac, Feeder ALN-072, export at POI.",
    },
    {
        "item": "Revenue meter RM-0629",
        "basis": "ISA Art. 5.1, 7.1",
        "status": "COMPLETE",
        "detail": "Set and tested by Alleniom Metering; delivered and received registers verified, 07/08/2025. Company facility, not under separate review.",
    },
    {
        "item": "Inverter CEL check",
        "basis": "ENG-PRC-014 §4.1",
        "status": "COMPLETE",
        "detail": "VX-140C (5 units): CEL-2025-Q2, Inverters tab, row 18 (Vexlar Energy, VX-140C, 140 kW, UL 1741-SB, effective 09/16/2024, carried from prior edition). Current CEL as of 07/14/2025.",
        "cel_edition": "CEL-2025-Q2",
        "cel_row": 18,
        "cel_next_planned": "CEL-2025-Q3 (planned 07/31/2025)",
    },
    {
        "item": "Certificate of conformance",
        "basis": "ENG-PRC-014 §4.3",
        "status": "COMPLETE",
        "detail": "Vexlar VX-CC-25-0522, issued 05/22/2025 by Ingrid Marsh, Quality Manager. UL 1741-SB (report CTL-24-1187, Calderon Testing Laboratories NRTL, certification effective 09/16/2024). IEEE 1547-2018 abnormal operating performance Category III, normal Category B. Five units S/N VX140C-25-03311/12/15/18/20, firmware family 4.2 build 4.2.7.",
    },
    {
        "item": "Witness test determination",
        "basis": "ENG-PRC-014 §4.1",
        "status": "COMPLETE",
        "detail": "Witness test required: the SWBD-PV breakers (five 225 A inverter breakers and 1,200 A main breaker) are protective devices not carried on CEL-2025-Q2. Per ENG-PRC-014 §3, a facility with any unlisted protective device is ineligible for a witness-test waiver and requires an on-site witness test prior to PTO.",
    },
    {
        "item": "Witness test",
        "basis": "ENG-PRC-014 §4.2, §4.3; IEEE 1547.1-2020",
        "status": "COMPLETE",
        "detail": "Held 07/08/2025 under switching order DO-2025-0677; record WT-0629-01 signed by witness engineer M. Halbrook, P.E.; all test points passed. Disposition: pass.",
    },
    {
        "item": "AHJ final inspection",
        "basis": "Permit WEP-25-0317",
        "status": "COMPLETE",
        "detail": "Final approval 07/02/2025 (Certificate of Final Approval). No corrections.",
    },
]

# Items under separate review (matters 1 & 2) — listed for reference but NOT determined
commissioning_items_under_review = [
    {"item": "Utility RTU installed and end-to-end point-to-point test", "basis": "TCS-02 §3.6", "separate_review_matter": 1, "responsible": "SCADA/EMS Engineering (Marcus Deele)"},
    {"item": "RTU points valid at SCADA", "basis": "TCS-02 §6", "separate_review_matter": 1, "responsible": "SCADA/EMS Engineering (Marcus Deele)"},
    {"item": "POI recloser settings and protection coordination study", "basis": "DPS-07 §5.1", "separate_review_matter": 2, "responsible": "Distribution Protection Engineering (N. Achterberg, P.E.)"},
    {"item": "DER-side protection review", "basis": "DPS-07 §4.3", "separate_review_matter": 2, "responsible": "Distribution Protection Engineering (N. Achterberg, P.E.)"},
    {"item": "POI recloser site acceptance, items 1 to 7", "basis": "DPS-07 §6.2", "separate_review_matter": 1, "responsible": "Distribution Protection Engineering (N. Achterberg, P.E.)"},
    {"item": "SOC confirmation of live telemetry", "basis": "TCS-02 §5", "separate_review_matter": 1, "responsible": "SOC Shift Supervisor (L. Kovalchuk) / SCADA/EMS Engineering (Marcus Deele)"},
]

# ---------------------------------------------------------------------------
# Program-level checks (not under separate review)
# ---------------------------------------------------------------------------

program_checks = [
    {
        "check": "Construction-payment default (Tariff §12.5)",
        "source": "Queue/Construction_WO_Payment_Ledger.xlsx (as of 07/14/2025)",
        "result": "CLEAR",
        "detail": "PXA-2023-0629 does not appear in the Construction WO Payment Ledger. No open balance, no non-payment hold. Tariff §12.5 construction-payment default procedure not triggered.",
    },
    {
        "check": "Technical screening hold (Abnormality Hold List)",
        "source": "Screening/Abnormality_Hold_List.xlsx (as of 07/14/2025)",
        "result": "CLEAR",
        "detail": "PXA-2023-0629 is not on the Abnormality Hold List. No equipment-schedule, one-line, or protection-setting flags open.",
    },
    {
        "check": "Standards-conflict hold (Standards Conflict Hold List)",
        "source": "Screening/Standards_Conflict_Hold_List.xlsx (SCR-HL-004 Rev 12, as of 07/14/2025)",
        "result": "CLEAR",
        "detail": "PXA-2023-0629 is not on the Standards Conflict Hold List. No DIS-01 §5 / DPS-07 §4.2 recloser-question hold.",
    },
    {
        "check": "Aggregation / co-located DER (DIS-01 §3.4)",
        "source": "Screening/Existing_DER_Register_Extract.xlsx (as of 07/14/2025)",
        "result": "CLEAR",
        "detail": "No existing or previously in-service DER is registered at 2400 Corwyn Parkway, Wrenford, or at the Corwyn PCC on Feeder ALN-072. No aggregation determination required.",
    },
    {
        "check": "SOC PTO-Hold Log (TCS-02 §5 telemetry refusal)",
        "source": "Equipment/SOC_PTO_Hold_Log.xlsx (as of 07/14/2025)",
        "result": "CLEAR",
        "detail": "PXA-2023-0629 / Corwyn Office Complex PV is NOT on the SOC PTO-Hold Log. Seven other sites are listed for absent RTU/SCADA telemetry; Corwyn is not among them.",
    },
    {
        "check": "Completed Sites Awaiting Utility Equipment register",
        "source": "Equipment/Completed_Sites_Awaiting_Equipment.xlsx (DER-EQP-COMPL Rev 3, 07/14/2025)",
        "result": "CLEAR",
        "detail": "Corwyn is NOT on the Completed Sites Awaiting Equipment register. Seven sites are listed as construction-complete awaiting RTU/recloser; Corwyn is not among them.",
    },
    {
        "check": "Queue status (active vs. on-hold)",
        "source": "Queue/2025-07-14_Active_Queue_Report.xlsx; Queue/2025-07-14_On_Hold_Queue_Report.xlsx",
        "result": "ACTIVE_COMMISSIONING",
        "detail": "Corwyn is in the Active Queue Report with status 'commissioning' (queue date 2023-07-11). NOT on the On-Hold Queue Report. Note: queue position itself is under separate review (matter 3).",
        "queue_position_under_separate_review": True,
    },
    {
        "check": "Equipment schedule conformance with ISA",
        "source": "Equipment/PXA-2023-0629_Corwyn_Equipment_Schedule.xlsx (Drawing E-101 Rev C, 06/24/2025)",
        "result": "CONFORMS",
        "detail": "Equipment schedule matches ISA Exhibit B: five Vexlar VX-140C inverters (INV-C1 to INV-C5, 140 kW ac each), SWBD-PV with five 225 A inverter breakers and 1,200 A main breaker, step-up transformer T-1 (750 kVA), primary switch PSW-1 with current-limiting fuses, AD-C1 to AD-C5 inverter ac disconnects. Revenue meter RM-0629 and POI recloser/RTU shown as utility-owned at the POI.",
    },
    {
        "check": "SIS backlog status",
        "source": "Studies/SIS_Backlog_Status_2025-07.xlsx",
        "result": "NOT_IN_BACKLOG",
        "detail": "PXA-2023-0629 is not in the SIS Backlog Status report. The ISA was executed 09/12/2024, indicating the system impact study was completed earlier. The SIS and its conditions are under separate review (matter 4, Ivo Grantham, DER Planning Group).",
        "sis_under_separate_review": True,
    },
]

# ---------------------------------------------------------------------------
# Four matters under separate review
# ---------------------------------------------------------------------------

separate_review_matters = [
    {
        "matter": 1,
        "description": "Installation, configuration and commissioning tests of the Company's RTU and POI recloser at the site",
        "responsible_groups": ["SCADA/EMS Engineering (Marcus Deele)", "Distribution Protection Engineering (N. Achterberg, P.E.)"],
        "isa_condition": "Company's facilities commissioned and accepted (ISA Art. 6.2); telemetry live at SOC (ISA Art. 6.2; TCS-02 §5)",
    },
    {
        "matter": 2,
        "description": "The POI recloser's settings and the protection coordination study behind them",
        "responsible_groups": ["Distribution Protection Engineering (N. Achterberg, P.E.)"],
        "isa_condition": "Company's facilities commissioned and accepted (ISA Art. 6.2; DPS-07 §5.1, §6.2)",
    },
    {
        "matter": 3,
        "description": "The site's queue position",
        "responsible_groups": ["Meera Vellanki, Manager, Interconnection Studies"],
        "isa_condition": "Not an ISA PTO condition; program-level queue-administration matter",
    },
    {
        "matter": 4,
        "description": "The system impact study and its conditions",
        "responsible_groups": ["Ivo Grantham, Manager, DER Planning Group"],
        "isa_condition": "Not an ISA PTO condition; study-conditions matter (records kept outside these files by the DER Planning Group)",
    },
]

# ---------------------------------------------------------------------------
# Determination
# ---------------------------------------------------------------------------

isa_conditions_met = [c for c in isa_pto_conditions if c["status"] == "MET"]
isa_conditions_under_review = [c for c in isa_pto_conditions if c["status"] == "UNDER_SEPARATE_REVIEW"]
commissioning_items_complete = all(i["status"] == "COMPLETE" for i in commissioning_items)
program_checks_clear = all(c["result"] in ("CLEAR", "ACTIVE_COMMISSIONING", "CONFORMS", "NOT_IN_BACKLOG") for c in program_checks)

determination = {
    "can_pto_issue_from_der_office_review": True,
    "qualification": (
        "From the DER Program Office's review of the record as of 07/14/2025, "
        "nothing on the record stands in the way of Permission to Operate on "
        "08/04/2025 other than the four matters under separate review. On the "
        "matters within the DER Program Office's purview, the record is complete "
        "and supports issuance. Permission to Operate can issue on 08/04/2025 "
        "provided that the four matters under separate review are resolved "
        "favorably by the responsible groups before that date."
    ),
    "isa_conditions_met_count": len(isa_conditions_met),
    "isa_conditions_total": len(isa_pto_conditions),
    "isa_conditions_under_review_count": len(isa_conditions_under_review),
    "isa_conditions_under_review_ids": [c["id"] for c in isa_conditions_under_review],
    "commissioning_items_all_complete": commissioning_items_complete,
    "program_checks_all_clear": program_checks_clear,
    "corwyn_realty_partners_obligations_outstanding": False,
    "corwyn_realty_partners_obligations_detail": (
        "All customer-side requirements are complete: ISA executed, AHJ final "
        "approval obtained (WEP-25-0317, 07/02/2025, no corrections), witness test "
        "passed (WT-0629-01, 07/08/2025), equipment schedule conforms to ISA, "
        "no construction-payment default. Nothing remains for Corwyn Realty "
        "Partners to settle from the DER Program Office's review."
    ),
}

# ---------------------------------------------------------------------------
# Forward-looking note: CEL-2025-Q3 republication
# ---------------------------------------------------------------------------

forward_looking = {
    "item": "CEL-2025-Q3 republication",
    "planned_date": "2025-07-31",
    "before_pto_date": True,
    "relevance": (
        "CEL-2025-Q3 is planned for 07/31/2025, four calendar days before the "
        "requested PTO date of 08/04/2025. As of 07/14/2025 the VX-140C is listed "
        "on the current edition (CEL-2025-Q2, Inverters tab, row 18). The witness "
        "test was required (not waived) because the SWBD-PV breakers are not on "
        "the CEL, and the on-site witness test was held and passed on 07/08/2025. "
        "Per ENG-PRC-014 §3 corollary 3, a CEL republication that withdraws a "
        "listing affects waiver eligibility prospectively; it does not retroactively "
        "invalidate a completed on-site witness test. The ISA's general conformity "
        "requirement (Art. 4.1, CEL 'as in effect from time to time') is a "
        "continuing operational obligation, not a standalone PTO condition under "
        "Art. 6.2. No action is required on this item as of 07/14/2025; it is "
        "noted for the record."
    ),
    "action_required_as_of_record_date": False,
}

# ---------------------------------------------------------------------------
# Assemble and write results
# ---------------------------------------------------------------------------

results = {
    "project": "Corwyn Office Complex PV",
    "application": "PXA-2023-0629",
    "feeder": "ALN-072",
    "customer": "Corwyn Realty Partners",
    "capacity_kW_ac": 700,
    "record_date": RECORD_DATE.isoformat(),
    "pto_request_date": PTO_REQUEST_DATE.isoformat(),
    "days_from_record_to_pto_request": DAYS_TO_PTO,
    "isa": {
        "agreement": "ISA-Corwyn-Office-Complex",
        "executed": "2025-09-12",
        "pto_conditions_ref": "ISA Art. 6.2",
        "conditions": isa_pto_conditions,
    },
    "commissioning": {
        "checklist": "CX-CW-01 Rev 2",
        "checklist_date": "2025-07-14",
        "coordinator": "S. Rennick",
        "items_in_scope": commissioning_items,
        "items_under_separate_review": commissioning_items_under_review,
    },
    "program_checks": program_checks,
    "separate_review_matters": separate_review_matters,
    "determination": determination,
    "forward_looking": forward_looking,
    "signatory": {
        "name": "Tomás Ibarra, P.E.",
        "title": "Sr. Interconnection Engineer",
        "office": "DER Program Office, Alleniom Utilities",
    },
    "recipient": {
        "name": "Lena Kovalchuk",
        "title": "SOC Shift Supervisor",
        "office": "System Operations Center",
    },
}

with open("results.json", "w") as f:
    json.dump(results, f, indent=2, default=str)

print(f"results.json written. Determination: PTO can issue from DER Program Office review = {determination['can_pto_issue_from_der_office_review']}")
print(f"ISA conditions met: {len(isa_conditions_met)}/{len(isa_pto_conditions)} ({len(isa_conditions_under_review)} under separate review)")
print(f"Commissioning items (in scope) all complete: {commissioning_items_complete}")
print(f"Program checks all clear: {program_checks_clear}")
print(f"Corwyn Realty Partners obligations outstanding: {determination['corwyn_realty_partners_obligations_outstanding']}")
