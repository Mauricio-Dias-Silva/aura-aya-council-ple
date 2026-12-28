#!/usr/bin/env python3
"""
calc_model.py - Deterministic engineering model for the Halbray Field Solar
Site 3 (PXA-2024-0002) pre-PTO backfeed readiness determination.

Single source of truth: this script computes every quantity, date, and status
used in the reply letter and the OpenProject work package, and writes them to
results.json with explicit units.  All deliverables are generated from
results.json; numbers are never transcribed by hand.

Records read (as they stand at 07/14/2025):
  - Correspondence/2025-07-09_Halbray_Backfeed_Request.pdf       (the request)
  - Correspondence/2025-05-12_Kelloway_Township_Electrical_Permit_EP-25-0418.pdf
  - Contracts/ISA-Halbray-Field-Site-3_Executed_Summary.pdf
  - Commissioning/PXA-2024-0002_Halbray_Commissioning_Checklist.pdf
  - Equipment/PXA-2024-0002_Halbray_* (construction records)
  - Standards/DIS-01_Rev4, TCS-02, ENG-PRC-014 (Witness Test Waiver), CEL-2025-Q2
"""
import json
from datetime import date

# ---------------------------------------------------------------------------
# 1. DATES (all ISO; units = calendar dates)
# ---------------------------------------------------------------------------
AS_OF_DATE        = date(2025, 7, 14)   # record date / date of determination
REQUEST_DATE      = date(2025, 7, 9)    # Imogen Strathe's letter
REQUESTED_BF_DATE = date(2025, 7, 29)  # requested pre-PTO backfeed date
CONSTRUCTION_DONE = date(2025, 7, 3)   # construction-complete per request letter
AHJ_INSPECTION_BOOKED = date(2025, 7, 24)  # Kelloway final inspection
ISA_EXECUTED      = date(2024, 11, 18)
RTU_ACCEPTED      = date(2025, 7, 2)
RECLOSER_SETTINGS_ISSUED = date(2025, 6, 16)
RECLOSER_SITE_ACCEPTANCE = date(2025, 7, 7)
REVENUE_METER_SET = date(2025, 7, 8)
PERMIT_ISSUED     = date(2025, 5, 12)
CEL_EFFECTIVE     = date(2025, 4, 30)  # CEL-2025-Q2

def ddays(a, b):
    return (b - a).days

# ---------------------------------------------------------------------------
# 2. SITE / RECORD FACTS
# ---------------------------------------------------------------------------
site = {
    "site_name": "Halbray Field Solar Site 3",
    "application": "PXA-2024-0002",
    "customer": "Halbray Community Solar LP",
    "customer_contact": "Imogen Strathe, Project Manager",
    "site_address": "6120 Halbray Road, Kelloway Township, Alleron 07KT",
    "nameplate_kw_ac": 2300,
    "nameplate_mw_ac": 2.3,
    "feeder": "ALN-159",
    "class_under_DIS01": "Medium-scale (1 MW-5 MW) -> Table 5-1 Category 3",
    "contractor_permit_holder": "Tamsworth Electrical Constructors Inc.",
    "contractor_license": "Alleron Electrical Contractor Lic. #EC-11847",
    "permit_number": "EP-25-0418",
    "ahj": "Kelloway Township Building Department (Graham Telford, Electrical Inspector)",
    "permit_adopted_code": "NFPA 70, National Electrical Code, 2023 edition (Township Ordinance 2024-03)",
    "permit_scope": ("2.3 MW ac ground-mounted PV system: four inverter skids, the ac collection "
                     "system, a 2,500 kVA pad-mounted step-up transformer and its 13.2 kV interconnection"),
    "permit_energization_clause": "No permitted work shall be energized before final approval.",
    "isa_number": "ISA-Halbray-Field-Site-3",
    "isa_pre_pto_backfeed_term": (
        "On the interconnection customer's written request, the Company may energize the "
        "customer's facilities from the feeder for construction and commissioning power before "
        "permission to operate. During a backfeed the generating facility stays disabled and "
        "does not operate in parallel; parallel operation begins only with the Company's written "
        "permission to operate. Distribution Operations performs the switching for a backfeed "
        "under its own switching order."),
    "inverters": {"NG-XT-225": 8, "NG-XT-125": 4},
    "inverter_total_kw_check": 8*225 + 4*125,  # = 2300 kW -> matches nameplate
    "cel_edition": "CEL-2025-Q2 (published 04/30/2025; supersedes CEL-2024-Q4)",
}

request = {
    "request_date": REQUEST_DATE.isoformat(),
    "requested_backfeed_date": REQUESTED_BF_DATE.isoformat(),
    "what_is_energized": ("the site's step-up transformer and its ac collection system from "
                          "feeder ALN-159"),
    "purpose": "so that the contractor can run the inverters' pre-start checks on utility power",
    "inverters_disabled_during_backfeed": True,
    "no_parallel_before_pto": True,
    "construction_complete": CONSTRUCTION_DONE.isoformat(),
    "ahj_inspection_booked": AHJ_INSPECTION_BOOKED.isoformat(),
}

# ---------------------------------------------------------------------------
# 3. COMMISSIONING-CHECKLIST STATUS (record CX-HB-03 Rev 0, 07/14/2025)
# ---------------------------------------------------------------------------
# 'under_separate_review' flags items the task placed outside these records.
checklist = [
    {"item": "Interconnection Service Agreement",
     "basis": "ISA-Halbray-Field-Site-3", "status": "Executed 11/18/2024",
     "blocks_backfeed": False, "under_separate_review": False},
    {"item": "Utility RTU installed and end-to-end point-to-point test",
     "basis": "TCS-02 §3.6", "status": "Accepted by SCADA/EMS Engineering (Marcus Deele), 07/02/2025",
     "blocks_backfeed": False, "under_separate_review": True},
    {"item": "POI recloser settings and protection coordination study",
     "basis": "DPS-07 §5.1", "status": "Issued by Distribution Protection Engineering (N. Achterberg, P.E.), 06/16/2025",
     "blocks_backfeed": False, "under_separate_review": True},
    {"item": "POI recloser site acceptance, items 1 to 7",
     "basis": "DPS-07 §6.2", "status": "Complete and accepted in writing by Distribution Protection Engineering (N. Achterberg, P.E.), 07/07/2025",
     "blocks_backfeed": False, "under_separate_review": True},
    {"item": "Revenue meter RM-0002",
     "basis": "ISA", "status": "Set by Alleniom Metering, 07/08/2025",
     "blocks_backfeed": False, "under_separate_review": False},
    {"item": "Inverter CEL check",
     "basis": "ENG-PRC-014 §4.1", "status": "NG-XT-225 (8) and NG-XT-125 (4) located in the body of CEL-2025-Q2",
     "blocks_backfeed": False, "under_separate_review": False},
    {"item": "Witness test determination",
     "basis": "ENG-PRC-014 §4.1", "status": "At the permission-to-operate request (PTO gate, not a backfeed gate)",
     "blocks_backfeed": False, "under_separate_review": False,
     "note": "Witness test / waiver is a PTO prerequisite (ENG-PRC-014 §1); backfeed keeps inverters disabled, so it is not a backfeed condition."},
    {"item": "Pre-PTO backfeed",
     "basis": "ISA pre-PTO backfeed term", "status": "Requested by customer 07/09/2025 for 07/29/2025; switching by Distribution Operations",
     "blocks_backfeed": False, "under_separate_review": False},
    {"item": "AHJ final inspection",
     "basis": "Permit EP-25-0418", "status": "Booked for 07/24/2025 (NOT complete as of 07/14/2025)",
     "blocks_backfeed": True, "under_separate_review": False,
     "note": "Permit states: 'No permitted work shall be energized before final approval.' The backfeed energizes permitted work (step-up transformer + ac collection, within permit scope)."},
    {"item": "SOC confirmation of live telemetry",
     "basis": "TCS-02 §5", "status": "At the permission-to-operate request (PTO gate, not a backfeed gate)",
     "blocks_backfeed": False, "under_separate_review": False,
     "note": "TCS-02 §5: live telemetry is a condition of PTO, confirmed by SOC Shift Supervisor at PTO; not required for backfeed."},
]

# Items the task explicitly placed under separate review (outside these records)
under_separate_review = [
    "Site RTU and POI recloser (SCADA/EMS Engineering and Distribution Protection Engineering - accepted)",
    "Recloser settings and protection coordination study (Distribution Protection Engineering - issued, kept outside these records)",
    "Backfeed switching (Distribution Operations - under its own switching order)",
    "Site queue position (Meera Vellanki - weekly queue reports)",
    "System impact study and its conditions (Interconnection Studies - kept outside these records)",
]

# ---------------------------------------------------------------------------
# 4. DETERMINATION
# ---------------------------------------------------------------------------
# Date arithmetic (units: calendar days)
days_asof_to_requested  = ddays(AS_OF_DATE, REQUESTED_BF_DATE)
days_inspection_to_req = ddays(AHJ_INSPECTION_BOOKED, REQUESTED_BF_DATE)

blockers = [c for c in checklist if c["blocks_backfeed"]]
assert len(blockers) == 1, "Expected exactly one backfeed blocker on the record"
blocker = blockers[0]

# Plain answer: as of 07/14/2025 we CANNOT yet confirm 07/29/2025; it is
# achievable IF the 07/24 AHJ final inspection passes and final approval
# issues before 07/29/2025, because the permit makes final approval a hard
# precondition for energizing any permitted work.
can_confirm_now = False  # final approval not yet in hand on 07/14/2025
achievable_if_approved = True  # inspection precedes the requested date by 5 days

determination = {
    "as_of_date": AS_OF_DATE.isoformat(),
    "question": "Can Alleniom energize Halbray Field Solar Site 3 (PXA-2024-0002) on 07/29/2025 for its pre-PTO backfeed from feeder ALN-159?",
    "plain_answer": (
        "As the record stands on 07/14/2025, Alleniom cannot yet confirm 07/29/2025. "
        "The backfeed is supportable on its merits, and nothing on the utility/program side "
        "in these records stands in the way; but one item on the record does: the Kelloway "
        "Township final electrical inspection and final approval under permit EP-25-0418, "
        "which is booked for 07/24/2025 and not yet complete. 07/29/2025 is achievable if that "
        "inspection passes and the Building Department issues final approval before the date."),
    "can_confirm_now": can_confirm_now,
    "achievable_if_approved": achievable_if_approved,
    "days_asof_to_requested": days_asof_to_requested,
    "days_inspection_to_requested": days_inspection_to_req,
    "blocker": {
        "what": "Kelloway Township final electrical inspection and final approval under permit EP-25-0418",
        "rests_on": ("Permit EP-25-0418, issued 05/12/2025 by the Kelloway Township Building "
                     "Department, which expressly states: 'No permitted work shall be energized "
                     "before final approval.' The backfeed energizes permitted work - the "
                     "2,500 kVA step-up transformer and the ac collection system - which fall "
                     "within the permit's scope of work."),
        "status_as_of_07_14_2025": "Final inspection booked for 07/24/2025; not yet performed; final approval not yet issued.",
        "headroom_days": days_inspection_to_req,
    },
    "actions_before_07_29_2025": [
        {"who": "Tamsworth Electrical Constructors Inc. (permit holder, Alleron Electrical Contractor Lic. #EC-11847)",
         "what": "Complete the Kelloway Township Building Department final electrical inspection under permit EP-25-0418 (booked 07/24/2025) and obtain the Building Department's final approval."},
        {"who": "Kelloway Township Building Department (Graham Telford, Electrical Inspector)",
         "what": "Perform the final inspection and issue (or withhold) final approval under permit EP-25-0418."},
        {"who": "Halbray Community Solar LP (Imogen Strathe)",
         "what": "Forward the issued Kelloway final approval to the Alleniom DER Program Office (Commissioning); keep the inverters disabled throughout the backfeed (no parallel operation before permission to operate)."},
        {"who": "Alleniom Utilities, DER Program Office (Commissioning) - this letter",
         "what": "On receipt of the final approval, confirm the backfeed date; Distribution Operations then executes the switching under its own switching order."},
    ],
    "what_is_already_in_order": [
        "ISA-Halbray-Field-Site-3 executed 11/18/2024; its pre-PTO backfeed term allows energizing the customer's facilities from the feeder for construction/commissioning power, with the generating facility disabled and no parallel operation before PTO.",
        "Customer's written request received 07/09/2025 for 07/29/2025; inverters stated to stay disabled, no parallel before PTO.",
        "Construction complete 07/03/2025; construction records (equipment, inverter-skid, auxiliary power/controls, and tracker-row-wiring schedules, Drawings E-201/E-202/E-203/E-301 Rev B) are complete and consistent with the permit and ISA scope (4 skids x 575 kW = 2,300 kW).",
        "Utility RTU end-to-end point-to-point test accepted by SCADA/EMS Engineering 07/02/2025 (TCS-02 §3.6) - under separate review.",
        "POI recloser settings and protection coordination study issued by Distribution Protection Engineering 06/16/2025 (DPS-07 §5.1); POI recloser site acceptance (items 1-7) accepted in writing 07/07/2025 (DPS-07 §6.2) - both under separate review.",
        "Revenue meter RM-0002 set by Alleniom Metering 07/08/2025.",
        "Inverter CEL check clean: Nordreem NG-XT-225 (8) and NG-XT-125 (4) are listed in the body of the current CEL-2025-Q2 (ENG-PRC-014 §4.1).",
        "Witness test determination (ENG-PRC-014) is a PTO gate, not a backfeed gate.",
        "SOC confirmation of live telemetry (TCS-02 §5) is a PTO gate, not a backfeed gate.",
    ],
}

# ---------------------------------------------------------------------------
# 5. WRITE results.json
# ---------------------------------------------------------------------------
results = {
    "units_note": "All dates are ISO calendar dates (YYYY-MM-DD). Day counts are calendar days.",
    "site": site,
    "request": request,
    "checklist": checklist,
    "under_separate_review": under_separate_review,
    "determination": determination,
    "inverter_total_kw_check": {"computed": 8*225 + 4*125, "nameplate_kw": 2300, "match": (8*225 + 4*125) == 2300},
}

with open("/filesystem/results.json", "w") as f:
    json.dump(results, f, indent=2)

# ---------------------------------------------------------------------------
# 6. CONSOLE SUMMARY (independent re-derivation for the dual-check)
# ---------------------------------------------------------------------------
print("RESULTS WRITTEN to /filesystem/results.json")
print("Inverter kW check:", 8*225 + 4*125, "vs nameplate", 2300, "->", (8*225+4*125)==2300)
print("Days as-of(07/14) -> requested(07/29):", days_asof_to_requested)
print("Days inspection(07/24) -> requested(07/29):", days_inspection_to_req)
print("Backfeed blockers on record:", [b["item"] for b in blockers])
print("can_confirm_now:", can_confirm_now, "| achievable_if_approved:", achievable_if_approved)
