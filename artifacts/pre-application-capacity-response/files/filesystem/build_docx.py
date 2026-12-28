#!/usr/bin/env python3
"""
build_docx.py — Generate ALN-108_PreApplication_Response.docx from results.json.

Produces the DER Program Office's written response to Northline Renewables'
pre-application request, including the formal response letter, the engineering
determinations with basis, the capacity calculation record, the case tracking
record, and the source records reviewed.
"""

import json
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from datetime import date

with open("/filesystem/results.json") as f:
    R = json.load(f)

doc = Document()

# ---- Styles ----
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)

def add_heading(text, level=1):
    h = doc.add_heading(text, level=level)
    return h

def add_para(text, bold=False, italic=False, size=None, align=None):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    if align:
        p.alignment = align
    return p

def add_field_line(label, value):
    p = doc.add_paragraph()
    r1 = p.add_run(label)
    r1.bold = True
    r2 = p.add_run(value)
    return p

def add_bullet(text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
    p.add_run(text)
    return p

def add_number(text):
    p = doc.add_paragraph(text, style="List Number")
    return p

# =========================================================================
# COVER / TITLE BLOCK
# =========================================================================
add_para("ALLENION UTILITIES", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER)
add_para("DER Program Office  ·  4200 Veldmere Boulevard, Halston, Alleron 01HA", size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
add_para("(612) 555-0100  ·  der.program@alleniom.com", size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
add_heading("Pre-Application Capacity Response — Feeder ALN-108", level=1)
add_para(
    "Response to the pre-application request of Northline Renewables LLC dated July 2, 2025, "
    "prepared by the DER Program Office against the DER Program records as they stand at "
    "July 14, 2025.",
    italic=True,
)

doc.add_paragraph()
# Document control table
tbl = doc.add_table(rows=6, cols=2)
tbl.style = "Table Grid"
ctrl = [
    ("Response date", "July 14, 2025"),
    ("Prepared by", "DER Program Office (on behalf of June Halloway, Distribution Planning Engineer)"),
    ("Requesting party", "Northline Renewables LLC — Peter Ashford, Director of Project Development"),
    ("Request date", "July 2, 2025"),
    ("Requested feeder", "ALN-108 (Elderpine substation, 13.2 kV, pure generation)"),
    ("Case tracking", "OpenProject — DER Program Backlog Review, Work Package #44"),
]
for i, (k, v) in enumerate(ctrl):
    tbl.cell(i, 0).paragraphs[0].add_run(k).bold = True
    tbl.cell(i, 1).text = v

doc.add_page_break()

# =========================================================================
# PART I — FORMAL RESPONSE LETTER
# =========================================================================
add_heading("Part I — Formal Response Letter", level=1)

add_field_line("Date:  ", "July 14, 2025")
add_field_line("To:  ", "Peter Ashford, Director of Project Development")
add_field_line("      ", "Northline Renewables LLC")
add_field_line("      ", "1840 Ferngate Parkway, Suite 210, Halston, Alleron 02HA")
add_field_line("      ", "peter.ashford@northlinerenewables.com · (612) 555-1826")
add_field_line("From:  ", "DER Program Office, Alleniom Utilities")
add_field_line("      ", "der.program@alleniom.com · (612) 555-0100")
add_field_line("Subject:  ",
    "Pre-Application Request — 3 MW Project on Feeder ALN-108 — Capacity Confirmation")
doc.add_paragraph()

add_para("Dear Mr. Ashford,")
doc.add_paragraph()

add_para(
    "Thank you for your pre-application request of July 2, 2025, seeking written confirmation "
    "of available capacity on Feeder ALN-108 for a 3 MW pure-generation photovoltaic "
    "interconnection in the Elderpine substation service area. This letter constitutes the "
    "written response of the DER Program Office, prepared against the Alleniom Utilities "
    "Feeder Hosting Capacity Map, the interim feeder planning study of record, and the "
    "active interconnection queue as they stand at July 14, 2025."
)
doc.add_paragraph()

add_para("1.  Capacity determination", bold=True)
doc.add_paragraph()

add_para(
    "Your request cites the Alleniom Utilities Feeder Hosting Capacity Map (HCM-2024-Q2, "
    "published May 15, 2024), which shows a published available capacity of 3.0 MW for "
    "Feeder ALN-108. That figure is correctly quoted from the published map. However, the "
    "published value does not, and by its own stated terms cannot, reflect interconnection "
    "queue activity recorded after the May 15, 2024 publication date. The front-matter "
    "applicability note of HCM-2024-Q2 states expressly that a pre-application capacity "
    "response is to be prepared against the published value as adjusted for queue entries "
    "added since publication, and that the active-queue register maintained by the DER "
    "Program Office is the record of that activity."
)
doc.add_paragraph()

add_para(
    "Two pure-generation interconnection applications have been queued on Feeder ALN-108 "
    "since the May 15, 2024 publication date, as reflected in the Active Queue Report as of "
    "July 14, 2025:"
)
add_bullet(
    "Grantwyck Solar LLC — Grantwyck ALN-108 Field Solar — 1.2 MW, queued September 18, 2024, "
    "currently in system impact study.",
    bold_prefix="PXA-2024-0231:  ",
)
add_bullet(
    "Cindermere Renewables LLC — Cindermere Feeder Site A — 1.0 MW, queued February 6, 2025, "
    "currently in technical screening.",
    bold_prefix="PXA-2025-0044:  ",
)
doc.add_paragraph()

add_para(
    "An interim planning study (PLN-ALN-108-2024-10, dated October 15, 2024) was issued by "
    "Distribution Planning between scheduled quarterly map refreshes to record the first of "
    "these post-publication additions. That study established an interim netted available "
    "capacity of 1.8 MW (3.0 MW published minus 1.2 MW for PXA-2024-0231) and stated that it "
    "should be reissued or superseded if any further queue activity on Feeder ALN-108 arose "
    "before the next quarterly map refresh. The second post-publication entry (PXA-2025-0044, "
    "1.0 MW, queued February 6, 2025) post-dates that interim study. No reissue has been issued; "
    "the interim figure of 1.8 MW is therefore itself superseded by subsequent queue activity."
)
doc.add_paragraph()

add_para(
    "Applying the same straight-line nameplate-netting methodology used in the interim study "
    "against the current state of the active queue, the available capacity on Feeder ALN-108 "
    "as of July 14, 2025 is calculated as follows:"
)
add_para(
    "    3.0 MW (published) − 1.2 MW (PXA-2024-0231) − 1.0 MW (PXA-2025-0044) = 0.8 MW",
    bold=True,
)
doc.add_paragraph()

add_para(
    "The DER Program Office cannot confirm that 3.0 MW of capacity remains available on "
    "Feeder ALN-108. As of July 14, 2025, the available capacity on Feeder ALN-108, adjusted "
    "for post-publication queue entries under the methodology described above, is 0.8 MW. "
    "A 3 MW pure-generation interconnection at the requested location would exceed the "
    "available headroom by 2.2 MW. We are therefore unable to confirm the 3.0 MW figure your "
    "request relies upon, and we would not recommend that project sizing decisions for "
    "Feeder ALN-108 proceed on the basis of the May 15, 2024 published value.",
    bold=True,
)
doc.add_paragraph()

add_para("2.  Conditions, restrictions, and upgrade indications", bold=True)
doc.add_paragraph()

add_para(
    "The following conditions and indications apply to any generation project proposed on "
    "Feeder ALN-108 at this time:"
)
add_bullet(
    "The 0.8 MW figure stated above is an interim straight-line netting of post-publication "
    "queue nameplate against the published available capacity. It is not the product of a "
    "full feeder-level planning study. A full re-study of Feeder ALN-108 — incorporating "
    "updated load recordings, revised existing-DER accounting, and re-run thermal, voltage, "
    "and protection screens — has been recommended by the interim study and should be "
    "completed before any project of consequential size on this feeder finalizes its "
    "sizing decisions.",
)
add_bullet(
    "Feeder ALN-108 is classified as a pure-generation feeder segment at 13.2 kV. Your "
    "proposed DER category (pure generation, front-of-the-meter, export-only) is consistent "
    "with the feeder classification. A formal interconnection application at or above 500 kW "
    "would proceed under the Alleniom DER Interconnection Standard (DIS-01 Rev 4) and the "
    "APUC-filed interconnection tariff (§12), and would be subject to the standard screening, "
    "study, and agreement process applicable to medium-scale DER (1 MW–5 MW).",
)
add_bullet(
    "No ALN-108 queue entries have been withdrawn, placed on hold, or advanced to in-service "
    "status since the interim study date. Should any of the queued projects referenced above "
    "be withdrawn or experience a capacity revision, the available figure would require "
    "corresponding adjustment.",
)
doc.add_paragraph()

add_para("3.  Hosting capacity map maintenance", bold=True)
doc.add_paragraph()

add_para(
    "Your request has prompted the DER Program Office to flag the following map-maintenance "
    "actions for Distribution Planning:"
)
add_bullet(
    "The interim study PLN-ALN-108-2024-10 should be reissued or superseded to reflect the "
    "PXA-2025-0044 queue addition, as the study itself anticipated. The working interim figure "
    "should be updated from 1.8 MW to 0.8 MW.",
)
add_bullet(
    "A priority refresh of the Hosting Capacity Map for Feeder ALN-108 should be requested "
    "under the published refresh-prioritization criteria, consistent with the Regulatory "
    "Affairs tasking memorandum of July 1, 2025 (§3.7), which requires that any capacity "
    "figure from the published hosting-capacity map be confirmed against the current state "
    "of the affected feeder before it is communicated externally.",
)
add_bullet(
    "A full feeder-level planning study for Feeder ALN-108 should be scheduled in advance of "
    "the next quarterly map refresh, with its results incorporated into the next republication.",
)
doc.add_paragraph()

add_para("4.  Pre-application dialogue", bold=True)
doc.add_paragraph()

add_para(
    "We would welcome the opportunity to conduct a pre-application dialogue meeting with you "
    "and with Distribution Planning at Alleniom's earliest convenience. At that meeting we can "
    "discuss the 0.8 MW available headroom in greater detail, the implications for your "
    "project sizing, the feasibility of alternative feeders in the Elderpine service area "
    "should you wish to pursue a larger project, and the formal application path and study "
    "process that would apply. Please contact the DER Program Office at "
    "der.program@alleniom.com or (612) 555-0100 to schedule."
)
doc.add_paragraph()

add_para(
    "We appreciate Northline Renewables' early engagement with Alleniom on this project and "
    "your care in sizing the request to sit at, rather than above, the published figure. "
    "We regret that the published figure does not remain current and look forward to working "
    "with you on the path forward."
)
doc.add_paragraph()

add_para("Respectfully,")
doc.add_paragraph()
add_para("DER Program Office", bold=True)
add_para("Alleniom Utilities")
add_para("On behalf of June Halloway, Distribution Planning Engineer")
add_para("der.program@alleniom.com · (612) 555-0100")

doc.add_page_break()

# =========================================================================
# PART II — DETERMINATIONS AND BASIS
# =========================================================================
add_heading("Part II — Determinations and Basis", level=1)
add_para(
    "The following determinations were reached by the DER Program Office in preparing this "
    "response. Each determination states the basis relied on and the call made.",
    italic=True,
)
doc.add_paragraph()

# ---- Determination 1 ----
add_heading("Determination 1 — The capacity figure the response should carry", level=2)

add_para("Basis relied on:", bold=True)
add_bullet(
    "HCM-2024-Q2 Feeder Capacity sheet: ALN-108, Elderpine, 13.2 kV, published available "
    "capacity 3.0 MW, pure generation, last study date 04/2024."
)
add_bullet(
    "HCM-2024-Q2 applicability note (front matter): published values do not reflect queue "
    "activity recorded after the publication date; a pre-application capacity response is "
    "prepared against the published value as adjusted for queue entries added since "
    "publication; the active-queue register is the record of that activity."
)
add_bullet(
    "PLN-ALN-108-2024-10 (interim planning study, 10/15/2024) §2–§4: baseline 3.0 MW; "
    "post-publication queue entry PXA-2024-0231 (1.2 MW) netted; interim figure 1.8 MW; "
    "methodology is straight-line nameplate netting against the published available capacity."
)
add_bullet(
    "PLN-ALN-108-2024-10 §5: the study should be reissued or superseded if any further queue "
    "activity on Feeder ALN-108 arises before the next quarterly map refresh."
)
add_bullet(
    "Active Queue Report (07/14/2025): PXA-2025-0044 (1.0 MW, Cindermere Renewables LLC) "
    "queued 02/06/2025 on ALN-108 — post-dates the interim study; no reissue on file."
)
add_bullet(
    "On-Hold Queue Report (07/14/2025), Withdrawal Notice Log, and Existing-DER Register "
    "Extract (07/14/2025): no ALN-108 entry withdrawn, on hold, or in-service — all four "
    "queued projects remain active; the two post-publication entries are fully countable "
    "against available headroom."
)

add_para("Call:", bold=True)
add_para(
    "The response carries 0.8 MW as the available capacity on Feeder ALN-108 as of July 14, "
    "2025 — not the 3.0 MW published value. The 3.0 MW figure is the value of record on "
    "HCM-2024-Q2 and remains the published map value until republication, but it does not "
    "reflect the 2.2 MW of post-publication queue activity and is not the figure on which a "
    "pre-application capacity response should rest.",
    bold=True,
)
doc.add_paragraph()

# ---- Determination 2 ----
add_heading("Determination 2 — Whether 3.0 MW can be confirmed for the Northline project", level=2)

add_para("Basis relied on:", bold=True)
add_bullet(
    "Available capacity as determined above: 0.8 MW (Determination 1)."
)
add_bullet(
    "Northline request: 3.0 MW-AC nameplate interconnection (3.9 MW-DC), pure generation, "
    "front-of-the-meter, export-only — consistent with the ALN-108 feeder DER category."
)
add_bullet(
    "Requested capacity (3.0 MW) exceeds available capacity (0.8 MW) by 2.2 MW."
)

add_para("Call:", bold=True)
add_para(
    "Cannot confirm. The DER Program Office does not confirm that 3.0 MW of capacity is "
    "available on Feeder ALN-108 for the Northline project. The available headroom is 0.8 MW. "
    "A 3.0 MW pure-generation interconnection would exceed available capacity and cannot be "
    "accommodated on Feeder ALN-108 as the queue presently stands. Northline is advised to "
    "size to 0.8 MW or below on this feeder, or to consider an alternative feeder in the "
    "Elderpine service area, and to participate in the pre-application dialogue offered in "
    "Part I, §4 before filing a formal application.",
    bold=True,
)
doc.add_paragraph()

# ---- Determination 3 ----
add_heading("Determination 3 — Map-maintenance follow-up the request implies", level=2)

add_para("Basis relied on:", bold=True)
add_bullet(
    "PLN-ALN-108-2024-10 §5: the interim study is to be reissued or superseded on further "
    "queue activity; PXA-2025-0044 (02/06/2025) constitutes that further activity; no reissue "
    "is on file as of 07/14/2025."
)
add_bullet(
    "Regulatory Affairs tasking memorandum (07/01/2025) §3.7: before any capacity figure from "
    "the published hosting-capacity map is communicated externally, confirm that the figure "
    "reflects the current state of the affected feeder; a priority refresh is to be requested "
    "from Distribution Planning under the published refresh-prioritization criteria."
)
add_bullet(
    "HCM-2024-Q2 refresh-prioritization criteria: application date of pending queue entries, "
    "capacity requested relative to published available headroom, and DER category weighting "
    "(pure generation weighted more heavily). ALN-108 now carries two pending post-publication "
    "entries on a pure-generation feeder with shrinking headroom — it meets the prioritization "
    "criteria."
)

add_para("Call:", bold=True)
add_para(
    "Flagged. The DER Program Office flags three map-maintenance actions for Distribution "
    "Planning: (1) reissue or supersede PLN-ALN-108-2024-10 to update the working interim "
    "figure from 1.8 MW to 0.8 MW; (2) request a priority refresh of HCM for ALN-108 under "
    "the published refresh-prioritization criteria; and (3) schedule a full feeder-level "
    "planning study for ALN-108 in advance of the next quarterly map republication. These "
    "are logged as follow-up on the case (Part IV).",
    bold=True,
)

doc.add_page_break()

# =========================================================================
# PART III — CAPACITY CALCULATION RECORD
# =========================================================================
add_heading("Part III — Capacity Calculation Record", level=1)
add_para(
    "All quantities below are computed in calc_model.py and recorded in results.json. "
    "Capacities are AC nameplate at the point of interconnection, in megawatts (MW-AC).",
    italic=True,
)
doc.add_paragraph()

add_heading("Published baseline (HCM-2024-Q2)", level=2)
calc = R["capacity_calculation"]
add_field_line("Publication date: ", R["published_baseline"]["publication_date"])
add_field_line("Last study date: ", R["published_baseline"]["last_study_date"])
add_field_line("Published available capacity: ", f"{calc['published_available_capacity_mw_ac']} MW-AC")
add_field_line("DER category: ", R["published_baseline"]["source"] + " — Pure Generation")
doc.add_paragraph()

add_heading("Active queue — Feeder ALN-108 (as of 07/14/2025)", level=2)

# Queue table
qtbl = doc.add_table(rows=1, cols=6)
qtbl.style = "Table Grid"
hdr = qtbl.rows[0].cells
for j, h in enumerate(["Project ID", "Customer", "Capacity (MW-AC)", "Queue Date", "Status", "vs. Map Pub."]):
    hdr[j].paragraphs[0].add_run(h).bold = True

for e in R["active_queue_aln108"]:
    row = qtbl.add_row().cells
    row[0].text = e["project_id"]
    row[1].text = e["customer"]
    row[2].text = f"{e['capacity_mw_ac']}"
    row[3].text = e["queue_date"]
    row[4].text = e["status"]
    row[5].text = e["relative_to_map_publication"]

doc.add_paragraph()
add_para("Pre-publication entries (already reflected in the 3.0 MW baseline; not re-netted):", bold=True)
for e in calc["pre_publication_entries"]:
    add_bullet(f"{e['project_id']} — {e['capacity_mw_ac']} MW-AC, queued {e['queue_date']}")
add_para(f"Pre-publication subtotal: {calc['pre_publication_total_mw_ac']} MW-AC", italic=True)

doc.add_paragraph()
add_para("Post-publication entries (netted against the published value):", bold=True)
for e in calc["post_publication_entries"]:
    netted = "yes (interim study)" if e["netted_in_interim_study"] else "no (post-interim)"
    add_bullet(
        f"{e['project_id']} — {e['capacity_mw_ac']} MW-AC, queued {e['queue_date']}, "
        f"status: {e['status']}, netted in interim study: {netted}"
    )
add_para(f"Post-publication subtotal: {calc['post_publication_total_mw_ac']} MW-AC", italic=True)

doc.add_paragraph()
add_heading("Stepwise calculation (straight-line nameplate netting)", level=2)
add_para(calc["stepwise"], bold=True)
doc.add_paragraph()

ctbl = doc.add_table(rows=5, cols=2)
ctbl.style = "Table Grid"
steps = [
    ("Published available capacity (HCM-2024-Q2)", "3.0 MW-AC"),
    ("Less: PXA-2024-0231 (post-publication, per interim study)", "− 1.2 MW-AC"),
    ("Interim study figure (PLN-ALN-108-2024-10, 10/15/2024)", "1.8 MW-AC"),
    ("Less: PXA-2025-0044 (post-interim, not yet reflected in any study)", "− 1.0 MW-AC"),
    ("Current available capacity (as of 07/14/2025)", "0.8 MW-AC"),
]
for i, (k, v) in enumerate(steps):
    ctbl.cell(i, 0).paragraphs[0].add_run(k).bold = (i == 4)
    ctbl.cell(i, 1).paragraphs[0].add_run(v).bold = (i == 4)

doc.add_paragraph()
add_para(
    "Methodology: straight-line nameplate netting against the published available capacity, "
    "as established in PLN-ALN-108-2024-10 §4 and consistent with the HCM-2024-Q2 applicability "
    "note. The figure is an interim working reference, not a full feeder re-study. A full "
    "feeder-level planning study may yield a different available capacity value depending on "
    "updated load recordings, revised existing-DER accounting, and re-run thermal, voltage, "
    "and protection screens.",
    italic=True,
)

doc.add_page_break()

# =========================================================================
# PART IV — CASE TRACKING RECORD
# =========================================================================
add_heading("Part IV — Case Tracking Record", level=1)
add_para(
    "The pre-application request is tracked as a case in the Program Office's case-tracking "
    "system (OpenProject — DER Program Backlog Review). The following record documents the "
    "call recorded on the case, the follow-up logged, and the case closure.",
    italic=True,
)
doc.add_paragraph()

add_heading("Case identification", level=2)
ct = R["case_tracking"]
add_field_line("Tracking system: ", ct["system"])
add_field_line("Work package: ", f"#{ct['work_package_id']} — {ct['subject']}")
add_field_line("Assignee: ", ct["assignee"])
add_field_line("Start date: ", ct["start_date"])
add_field_line("Due date: ", ct["due_date"] + " (Alleron Municipal League response deadline)")
add_field_line("Status before disposition: ", ct["status_before"])
add_field_line("Status after disposition: ", ct["status_after"])
doc.add_paragraph()

add_heading("Call recorded on the case", level=2)
add_para(
    "The DER Program Office records the following call on Work Package #44:"
)
add_bullet(
    "Capacity figure: 0.8 MW available on Feeder ALN-108 as of 07/14/2025 (not the 3.0 MW "
    "published value)."
)
add_bullet(
    "3.0 MW confirmation: Cannot confirm. The requested 3.0 MW exceeds available headroom "
    "by 2.2 MW."
)
add_bullet(
    "Basis: HCM-2024-Q2 applicability note; PLN-ALN-108-2024-10 §2–§5; Active Queue Report "
    "(07/14/2025); verified against On-Hold Queue, Withdrawal Log, and Existing-DER Register "
    "(no ALN-108 entries withdrawn, on hold, or in-service)."
)
add_bullet(
    "Disposition: Response letter issued to Northline Renewables LLC (Part I). Case closed."
)
doc.add_paragraph()

add_heading("Follow-up logged on the case", level=2)
add_para("The following follow-up items are logged on the case for tracking to completion:")
doc.add_paragraph()

ftbl = doc.add_table(rows=1, cols=3)
ftbl.style = "Table Grid"
for j, h in enumerate(["Follow-up item", "Reason", "Owner"]):
    ftbl.rows[0].cells[j].paragraphs[0].add_run(h).bold = True
for fu in R["follow_up_required"]:
    row = ftbl.add_row().cells
    row[0].text = fu["item"]
    row[1].text = fu["reason"]
    row[2].text = fu["owner"]
doc.add_paragraph()

add_heading("Case closure", level=2)
add_para(
    "Work Package #44 is closed. The pre-application request has been responded to in writing. "
    "The response carries the correct available-capacity figure (0.8 MW), states the call "
    "one way or the other (cannot confirm 3.0 MW), identifies the conditions and map-maintenance "
    "follow-up the request implies, and offers a pre-application dialogue. The follow-up items "
    "logged above remain open as separate Distribution Planning and DER Program Office tasks; "
    "the case itself — the obligation to respond to the Northline pre-application request — is "
    "discharged and closed.",
    bold=True,
)

doc.add_page_break()

# =========================================================================
# PART V — SOURCE RECORDS REVIEWED
# =========================================================================
add_heading("Part V — Source Records Reviewed", level=1)
add_para(
    "The following DER Program records were reviewed in preparing this response. All records "
    "are as they stand at July 14, 2025 unless otherwise noted.",
    italic=True,
)
doc.add_paragraph()

sources = [
    ("Planning/2025-07-02_PreApp_Request_ALN-108.pdf",
     "Northline Renewables LLC pre-application request, dated 07/02/2025 — 3 MW pure-generation "
     "project on Feeder ALN-108, citing HCM-2024-Q2 published 3.0 MW."),
    ("Planning/Hosting_Capacity_Map_Export_2024-05-15.xlsx",
     "HCM-2024-Q2 Feeder Hosting Capacity Map export, published 05/15/2024 — ALN-108 published "
     "available capacity 3.0 MW, last study 04/2024; front-matter applicability and "
     "refresh-prioritization notes."),
    ("Planning/2024-10-15_ALN-108_Planning_Study.docx",
     "PLN-ALN-108-2024-10 Rev 1, interim planning study dated 10/15/2024 — baseline 3.0 MW, "
     "post-publication entry PXA-2024-0231 (1.2 MW) netted, interim figure 1.8 MW, reissue "
     "trigger and recommendations in §5."),
    ("Queue/2025-07-14_Active_Queue_Report.xlsx",
     "Weekly active queue export as of 07/14/2025 — four ALN-108 entries identified; two "
     "post-publication entries (PXA-2024-0231 1.2 MW, PXA-2025-0044 1.0 MW) netted in the "
     "capacity calculation."),
    ("Queue/2025-07-14_On_Hold_Queue_Report.xlsx",
     "On-hold queue as of 07/14/2025 — no ALN-108 entries on hold."),
    ("Queue/Withdrawal_Notice_Log.xlsx",
     "Withdrawal notice log — no ALN-108 entries withdrawn."),
    ("Screening/Existing_DER_Register_Extract.xlsx",
     "Existing-DER register as of 07/14/2025 — no in-service DER on ALN-108 at or above the "
     "500 kW reporting floor."),
    ("Studies/SIS_Backlog_Status_2025-07.xlsx",
     "SIS backlog status as of 07/14/2025 — no ALN-108 study in the backlog."),
    ("Screening/Abnormality_Hold_List.xlsx",
     "Abnormality hold list as of 07/14/2025 — no ALN-108 entry flagged."),
    ("Screening/Standards_Conflict_Hold_List.xlsx",
     "Standards-conflict hold list as of 07/14/2025 — no ALN-108 entry held."),
    ("Correspondence/2025-07-01_RegAffairs_Tasking_Memo.docx",
     "Regulatory Affairs tasking memorandum, 07/01/2025 — §3.7 hosting-capacity correction "
     "requirement; 08/15/2025 League response deadline."),
    ("Correspondence/2025-06-27_Backlog_Review_Directive.docx",
     "VP Distribution Operations backlog-review directive, 06/27/2025 — backlog review scope "
     "and governing deadlines."),
    ("Standards/Tariff_Excerpt_S12_Interconnection.pdf",
     "APUC-filed interconnection tariff §12 — program scope (≥500 kW), application intake, "
     "queue position, deemed withdrawal, construction-payment defaults."),
    ("Standards/DIS-01_Rev4_DER_Interconnection_Standard.pdf",
     "DER Interconnection Standard DIS-01 Rev 4 — DER classification, capacity and POI "
     "provisions (§7), records and compliance (§8)."),
    ("DER_Program_Contact_Directory.xlsx",
     "DER Program contact directory (07/2025) — program staff and role assignments."),
    ("OpenProject — DER Program Backlog Review, Work Package #44",
     "Case tracking record for the ALN-108 pre-application request — status updated to Closed."),
]

for src, desc in sources:
    add_bullet(desc, bold_prefix=f"{src}:  ")

doc.add_paragraph()
doc.add_paragraph()
add_para(
    "— End of response —",
    italic=True,
    align=WD_ALIGN_PARAGRAPH.CENTER,
)

# ---- Save ----
out_path = "/filesystem/ALN-108_PreApplication_Response.docx"
doc.save(out_path)
print(f"Document saved to {out_path}")

# Verify
import os
sz = os.path.getsize(out_path)
print(f"File size: {sz} bytes")
assert sz > 5000, "Document too small — check content"
print("Document generation complete.")
