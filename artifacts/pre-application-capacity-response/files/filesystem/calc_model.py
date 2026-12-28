#!/usr/bin/env python3
"""
calc_model.py — Deterministic capacity model for the ALN-108 pre-application response.

Single source of truth: computes every engineering quantity for the pre-application
capacity determination on Feeder ALN-108 (Elderpine substation, 13.2 kV, pure generation)
as of the DER Program records date 07/14/2025, and writes structured results to
results.json with explicit units.

Methodology follows:
  - HCM-2024-Q2 (Hosting Capacity Map, published 05/15/2024) applicability note:
    "A pre-application capacity response is prepared against the published value
     as adjusted for queue entries added since publication."
  - PLN-ALN-108-2024-10 (interim planning study, 10/15/2024) §4:
    straight-line nameplate netting against the published available capacity.
"""

import json
from datetime import date

# ---------------------------------------------------------------------------
# 1. PUBLISHED BASELINE (HCM-2024-Q2, published 05/15/2024)
# ---------------------------------------------------------------------------
PUBLISHED_AVAILABLE_MW = 3.0          # MW-AC, from HCM-2024-Q2 Feeder Capacity sheet
MAP_PUBLICATION_DATE = "2024-05-15"
LAST_STUDY_DATE = "2024-04"            # underlying study of record for ALN-108
FEEDER = "ALN-108"
SUBSTATION = "Elderpine"
NOMINAL_VOLTAGE_KV = 13.2
DER_CATEGORY = "Pure Generation"

# ---------------------------------------------------------------------------
# 2. ACTIVE QUEUE — ALN-108 entries (Active Queue Report, as of 07/14/2025)
#    Capacity shown as filed (Notes tab: "Capacity is shown as filed").
# ---------------------------------------------------------------------------
queue_entries = [
    {
        "project_id": "PXA-2023-0894",
        "customer": "Ravenford Data Services",
        "site": "Ravenford Campus Rooftop PV",
        "capacity_mw": 1.1,
        "feeder": "ALN-108",
        "queue_date": "2023-11-20",
        "status": "ISA executed",
        "relative_to_publication": "before",   # before 05/15/2024
    },
    {
        "project_id": "PXA-2024-0091",
        "customer": "Fenwyn Industries Corp",
        "site": "Fenwyn Facility 3 Array",
        "capacity_mw": 0.690,                   # 690 kW
        "feeder": "ALN-108",
        "queue_date": "2024-04-03",
        "status": "construction",
        "relative_to_publication": "before",   # before 05/15/2024
    },
    {
        "project_id": "PXA-2024-0231",
        "customer": "Grantwyck Solar LLC",
        "site": "Grantwyck ALN-108 Field Solar",
        "capacity_mw": 1.2,
        "feeder": "ALN-108",
        "queue_date": "2024-09-18",
        "status": "system impact study",
        "relative_to_publication": "after",     # after 05/15/2024
    },
    {
        "project_id": "PXA-2025-0044",
        "customer": "Cindermere Renewables LLC",
        "site": "Cindermere Feeder Site A",
        "capacity_mw": 1.0,
        "feeder": "ALN-108",
        "queue_date": "2025-02-06",
        "status": "technical screening",
        "relative_to_publication": "after",     # after 05/15/2024
    },
]

# ---------------------------------------------------------------------------
# 3. INTERIM PLANNING STUDY (PLN-ALN-108-2024-10, dated 10/15/2024)
# ---------------------------------------------------------------------------
INTERIM_STUDY_DOC = "PLN-ALN-108-2024-10"
INTERIM_STUDY_DATE = "2024-10-15"
INTERIM_STUDY_IDENTIFIED_MW = 1.2        # PXA-2024-0231 only
INTERIM_STUDY_FIGURE_MW = PUBLISHED_AVAILABLE_MW - INTERIM_STUDY_IDENTIFIED_MW  # 1.8 MW

# ---------------------------------------------------------------------------
# 4. CAPACITY CALCULATION — straight-line nameplate netting (per §4 methodology)
# ---------------------------------------------------------------------------
pre_publication = [e for e in queue_entries if e["relative_to_publication"] == "before"]
post_publication = [e for e in queue_entries if e["relative_to_publication"] == "after"]

post_pub_total_mw = sum(e["capacity_mw"] for e in post_publication)
available_capacity_mw = PUBLISHED_AVAILABLE_MW - post_pub_total_mw

# Entries the interim study already netted
interim_netted = [e for e in post_publication
                  if e["queue_date"] < INTERIM_STUDY_DATE.replace("-", "")]
# Entries post-dating the interim study (require reissue per §5)
post_interim = [e for e in post_publication
                if e["queue_date"] >= INTERIM_STUDY_DATE.replace("-", "")]
post_interim_total_mw = sum(e["capacity_mw"] for e in post_interim)

# ---------------------------------------------------------------------------
# 5. NORTHLINE REQUEST
# ---------------------------------------------------------------------------
requested_capacity_mw = 3.0            # MW-AC (nameplate AC interconnection request)
requested_dc_mw = 3.9                  # MW-DC (approximate)
request_date = "2025-07-02"
requester = "Northline Renewables LLC"
contact = "Peter Ashford, Director of Project Development"
project_name = "Elderpine Solar I"
der_category_request = "Pure generation"
interconnection_type = "Front-of-the-meter, export-only"

# ---------------------------------------------------------------------------
# 6. DETERMINATION
# ---------------------------------------------------------------------------
can_confirm = requested_capacity_mw <= available_capacity_mw
shortfall_mw = requested_capacity_mw - available_capacity_mw

# ---------------------------------------------------------------------------
# 7. RESULTS JSON
# ---------------------------------------------------------------------------
results = {
    "meta": {
        "model": "calc_model.py",
        "feeder": FEEDER,
        "substation": SUBSTATION,
        "nominal_voltage_kv": NOMINAL_VOLTAGE_KV,
        "der_category": DER_CATEGORY,
        "records_as_of": "2025-07-14",
        "request_date": request_date,
        "requester": requester,
        "generated": date.today().isoformat(),
    },
    "published_baseline": {
        "source": "HCM-2024-Q2 (Feeder Hosting Capacity Map)",
        "publication_date": MAP_PUBLICATION_DATE,
        "last_study_date": LAST_STUDY_DATE,
        "published_available_capacity_mw_ac": PUBLISHED_AVAILABLE_MW,
        "applicability_note": (
            "Published values do not reflect interconnection queue activity "
            "recorded after the publication date; the active-queue register "
            "maintained by the DER Program Office is the record of that activity. "
            "A pre-application capacity response is prepared against the published "
            "value as adjusted for queue entries added since publication."
        ),
    },
    "interim_study": {
        "document": INTERIM_STUDY_DOC,
        "date": INTERIM_STUDY_DATE,
        "baseline_mw_ac": PUBLISHED_AVAILABLE_MW,
        "netted_entries_mw_ac": INTERIM_STUDY_IDENTIFIED_MW,
        "interim_figure_mw_ac": round(INTERIM_STUDY_FIGURE_MW, 1),
        "reissue_trigger": (
            "Study §5 states it should be reissued or superseded if any further "
            "queue activity on Feeder ALN-108 arises before the next quarterly "
            "map refresh."
        ),
        "reissued": False,
    },
    "active_queue_aln108": [
        {
            "project_id": e["project_id"],
            "customer": e["customer"],
            "site": e["site"],
            "capacity_mw_ac": e["capacity_mw"],
            "queue_date": e["queue_date"],
            "status": e["status"],
            "relative_to_map_publication": e["relative_to_publication"],
        }
        for e in queue_entries
    ],
    "capacity_calculation": {
        "method": "straight-line nameplate netting (per PLN-ALN-108-2024-10 §4)",
        "published_available_capacity_mw_ac": PUBLISHED_AVAILABLE_MW,
        "pre_publication_entries": [
            {"project_id": e["project_id"], "capacity_mw_ac": e["capacity_mw"],
             "queue_date": e["queue_date"]}
            for e in pre_publication
        ],
        "pre_publication_total_mw_ac": round(sum(e["capacity_mw"] for e in pre_publication), 3),
        "pre_publication_note": "Already reflected in the 3.0 MW published baseline; not re-netted.",
        "post_publication_entries": [
            {"project_id": e["project_id"], "capacity_mw_ac": e["capacity_mw"],
             "queue_date": e["queue_date"], "status": e["status"],
             "netted_in_interim_study": e["queue_date"] < INTERIM_STUDY_DATE.replace("-", "")}
            for e in post_publication
        ],
        "post_publication_total_mw_ac": round(post_pub_total_mw, 3),
        "post_interim_entries": [
            {"project_id": e["project_id"], "capacity_mw_ac": e["capacity_mw"],
             "queue_date": e["queue_date"], "status": e["status"]}
            for e in post_interim
        ],
        "post_interim_total_mw_ac": round(post_interim_total_mw, 3),
        "interim_study_figure_mw_ac": round(INTERIM_STUDY_FIGURE_MW, 1),
        "current_available_capacity_mw_ac": round(available_capacity_mw, 3),
        "calculation": (
            f"{PUBLISHED_AVAILABLE_MW} - {post_pub_total_mw} = {round(available_capacity_mw, 3)} MW"
        ),
        "stepwise": (
            f"3.0 (published) - 1.2 (PXA-2024-0231, interim study) = 1.8; "
            f"1.8 - 1.0 (PXA-2025-0044, post-interim) = {round(available_capacity_mw, 3)} MW"
        ),
    },
    "determination": {
        "request": {
            "requester": requester,
            "contact": contact,
            "project_name": project_name,
            "requested_capacity_mw_ac": requested_capacity_mw,
            "requested_dc_mw": requested_dc_mw,
            "der_category": der_category_request,
            "interconnection_type": interconnection_type,
            "request_date": request_date,
        },
        "published_figure_cited_by_requester_mw_ac": PUBLISHED_AVAILABLE_MW,
        "current_available_capacity_mw_ac": round(available_capacity_mw, 3),
        "can_confirm_requested_capacity": can_confirm,
        "shortfall_mw_ac": round(shortfall_mw, 3),
        "call": (
            "CANNOT CONFIRM 3.0 MW. The published 3.0 MW figure is not current. "
            f"After netting post-publication queue entries totalling {round(post_pub_total_mw, 3)} MW, "
            f"available capacity is {round(available_capacity_mw, 3)} MW. "
            "A 3 MW project exceeds available headroom."
        ),
        "basis": [
            "HCM-2024-Q2 applicability note: responses adjust the published value for queue entries added since publication.",
            "PLN-ALN-108-2024-10 (10/15/2024) §4: interim figure 3.0 - 1.2 = 1.8 MW.",
            "Active Queue Report (07/14/2025): PXA-2025-0044 (1.0 MW) queued 02/06/2025, post-dating the interim study.",
            "No ALN-108 entries withdrawn, on hold, or in-service (verified against On-Hold Queue, Withdrawal Log, Existing DER Register).",
        ],
    },
    "follow_up_required": [
        {
            "item": "Reissue or supersede PLN-ALN-108-2024-10",
            "reason": "Interim study §5 requires reissue on further queue activity; PXA-2025-0044 post-dates it.",
            "owner": "Distribution Planning (June Halloway)",
        },
        {
            "item": "Request priority HCM refresh for ALN-108",
            "reason": "RegAffairs Tasking Memo §3.7; HCM refresh-prioritization criteria (pending queue, capacity relative to headroom, pure-generation weighting).",
            "owner": "Distribution Planning (June Halloway)",
        },
        {
            "item": "Schedule full feeder-level planning study for ALN-108",
            "reason": "PLN-ALN-108-2024-10 §5 recommendation; 0.8 MW is straight-line netting, not a full re-study.",
            "owner": "DER Planning Group (Ivo Grantham) / Distribution Planning (June Halloway)",
        },
        {
            "item": "Offer pre-application dialogue meeting",
            "reason": "Requested by Northline; advise on 0.8 MW limit, alternative feeders, and formal application path.",
            "owner": "DER Program Office",
        },
    ],
    "case_tracking": {
        "system": "OpenProject — DER Program Backlog Review (project id 3)",
        "work_package_id": 44,
        "subject": "Respond to the Feeder ALN-108 pre-application request",
        "assignee": "June Halloway",
        "start_date": "2025-07-02",
        "due_date": "2025-08-15",
        "status_before": "New",
        "status_after": "Closed",
        "disposition": "Response issued; 3.0 MW cannot be confirmed; 0.8 MW available; interim study reissue and HCM refresh flagged.",
    },
}

with open("/filesystem/results.json", "w") as f:
    json.dump(results, f, indent=2)

print("=== RESULTS WRITTEN TO results.json ===")
print(json.dumps(results["capacity_calculation"], indent=2))
print()
print(json.dumps(results["determination"], indent=2))
