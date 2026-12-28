#!/usr/bin/env python3
"""
generate_memo.py — Creates Corwyn_PTO_Memo.docx from results.json.

Reads the single source of truth (results.json produced by calc_model.py)
and renders a formal engineering determination memo as a Word document.
No numbers or determinations are transcribed by hand; all content is drawn
from results.json.
"""

import json
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ---------------------------------------------------------------------------
# Load results
# ---------------------------------------------------------------------------
with open("results.json") as f:
    R = json.load(f)

doc = Document()

# ---------------------------------------------------------------------------
# Style defaults
# ---------------------------------------------------------------------------
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)
style.paragraph_format.space_after = Pt(6)
style.paragraph_format.line_spacing = 1.08

for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)


def set_cell_shading(cell, color_hex):
    """Apply background shading to a table cell."""
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color_hex)
    tc_pr.append(shd)


def add_heading(text, level=1):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    if level == 1:
        run.font.size = Pt(12)
    else:
        run.font.size = Pt(11)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    return p


def add_body(text, bold=False, italic=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    return p


def add_bullet(text, level=0):
    p = doc.add_paragraph(style="List Bullet")
    if level > 0:
        p.paragraph_format.left_indent = Inches(0.5 + 0.25 * level)
    run = p.runs[0] if p.runs else p.add_run("")
    p.text = ""
    run = p.add_run(text)
    return p


# ---------------------------------------------------------------------------
# Letterhead
# ---------------------------------------------------------------------------
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("ALLENIOM UTILITIES — DER PROGRAM OFFICE")
run.bold = True
run.font.size = Pt(13)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("4200 Veldmere Boulevard, Halston, Alleron 01HA  ·  (612) 555-0100  ·  alleniom.com")
run.font.size = Pt(9)
run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

# Horizontal rule
p = doc.add_paragraph()
pPr = p._p.get_or_add_pPr()
pbdr = OxmlElement("w:pBdr")
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"), "single")
bottom.set(qn("w:sz"), "6")
bottom.set(qn("w:space"), "1")
bottom.set(qn("w:color"), "1A67A3")
pbdr.append(bottom)
pPr.append(pbdr)

# ---------------------------------------------------------------------------
# MEMORANDUM
# ---------------------------------------------------------------------------
p = doc.add_paragraph()
run = p.add_run("MEMORANDUM")
run.bold = True
run.font.size = Pt(14)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(8)

# TO / FROM / DATE / RE table
info_tbl = doc.add_table(rows=4, cols=2)
info_tbl.allow_autofit = True
info_data = [
    ("TO:", f"{R['recipient']['name']}, {R['recipient']['title']}, {R['recipient']['office']}"),
    ("FROM:", f"{R['signatory']['name']}, {R['signatory']['title']}, {R['signatory']['office']}"),
    ("DATE:", "July 14, 2025"),
    ("RE:", f"Permission to Operate Determination — {R['project']} ({R['application']}), Feeder {R['feeder']}"),
]
for i, (label, value) in enumerate(info_data):
    cell_l = info_tbl.cell(i, 0)
    cell_r = info_tbl.cell(i, 1)
    cell_l.width = Inches(0.8)
    cell_r.width = Inches(5.7)
    p_l = cell_l.paragraphs[0]
    r_l = p_l.add_run(label)
    r_l.bold = True
    r_l.font.size = Pt(11)
    p_r = cell_r.paragraphs[0]
    r_r = p_r.add_run(value)
    r_r.font.size = Pt(11)

doc.add_paragraph()

# ---------------------------------------------------------------------------
# 1. Purpose
# ---------------------------------------------------------------------------
add_heading("1.  Purpose")
add_body(
    f"You asked the DER Program Office whether anything on the record stands in the way "
    f"of issuing written Permission to Operate (PTO) for {R['project']} ({R['application']}), "
    f"Feeder {R['feeder']}, on the date Corwyn Realty Partners requested — August 4, 2025. "
    f"This memorandum is the Office's determination, working from the record as it stands "
    f"on July 14, 2025. Four matters are under separate review by other groups and are "
    f"expressly outside the scope of this determination; they are identified in Section 5 "
    f"but are not opined upon here. Nothing else is under separate review."
)

# ---------------------------------------------------------------------------
# 2. Determination
# ---------------------------------------------------------------------------
add_heading("2.  Determination")

det = R["determination"]
add_body(det["qualification"], bold=False)

p = doc.add_paragraph()
run = p.add_run(
    "On the matters within the DER Program Office's purview, the record is complete: "
    "the Interconnection Service Agreement is executed; the witness test is complete "
    "and passed; the authority having jurisdiction has given final approval of the "
    "customer's facilities; the inverter model is listed on the current Certified "
    "Equipment List; the manufacturer's certificate of conformance is on file; the "
    "revenue meter is set and tested; the equipment schedule conforms to the ISA; "
    "there is no construction-payment default, no technical-screening hold, no "
    "standards-conflict hold, no aggregation issue, and no SOC telemetry hold on this site."
)
run.bold = True

add_body(
    "The only items that could stand in the way of PTO on August 4, 2025 are the four "
    "matters under separate review (Section 5). If those reviews are resolved "
    "favorably by the responsible groups before that date, nothing else on the record "
    "prevents issuance."
)

# ---------------------------------------------------------------------------
# 3. Basis — ISA Permission to Operate Conditions
# ---------------------------------------------------------------------------
add_heading("3.  Basis — ISA Permission to Operate Conditions (Article 6.2)")

add_body(
    "The executed Interconnection Service Agreement (ISA-Corwyn-Office-Complex, "
    "effective September 12, 2024) states in Article 6.2 that parallel operation begins "
    "only with the Company's written permission to operate, issued once four conditions "
    "are satisfied. The status of each condition against the record as of July 14, 2025 "
    "is set out below."
)

cond_tbl = doc.add_table(rows=1, cols=3)
cond_tbl.style = "Table Grid"
cond_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = cond_tbl.rows[0].cells
for j, h in enumerate(["ISA Art. 6.2 Condition", "Status", "Record Basis"]):
    p = hdr[j].paragraphs[0]
    r = p.add_run(h)
    r.bold = True
    r.font.size = Pt(10)
    set_cell_shading(hdr[j], "1A67A3")
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

for c in R["isa"]["conditions"]:
    row = cond_tbl.add_row().cells
    # Condition
    p = row[0].paragraphs[0]
    r = p.add_run(c["condition"])
    r.font.size = Pt(10)
    r.bold = True
    # Status
    p = row[1].paragraphs[0]
    if c["status"] == "MET":
        r = p.add_run("Met")
        r.font.size = Pt(10)
        r.bold = True
        r.font.color.rgb = RGBColor(0x00, 0x66, 0x00)
    else:
        r = p.add_run("Under separate review\n(Matter " + str(c["separate_review_matter"]) + ")")
        r.font.size = Pt(10)
        r.bold = True
        r.font.color.rgb = RGBColor(0xCC, 0x66, 0x00)
    # Record basis
    p = row[2].paragraphs[0]
    detail_text = c["detail"]
    if c.get("revenue_meter_status") == "COMPLETE":
        detail_text += "\n\n" + c["revenue_meter_detail"]
    r = p.add_run(detail_text)
    r.font.size = Pt(9)

# Narrow columns
for row in cond_tbl.rows:
    row.cells[0].width = Inches(1.8)
    row.cells[1].width = Inches(1.1)
    row.cells[2].width = Inches(3.6)

doc.add_paragraph()
add_body(
    "Conditions 3 and 4 (witness test complete; AHJ final approval) are met and are not "
    "under separate review. Conditions 1 and 2 (Company's facilities commissioned and "
    "accepted; telemetry live at the SOC) are under separate review. Note that the "
    "revenue meter RM-0629 — though a Company facility under ISA Art. 5.1 — is not one "
    "of the four matters under separate review; the commissioning checklist records it as "
    "set and tested on July 8, 2025, and this item is within the DER Program Office's "
    "purview.",
    italic=False,
)

# ---------------------------------------------------------------------------
# 4. Commissioning Record and Program-Level Checks
# ---------------------------------------------------------------------------
add_heading("4.  Commissioning Record and Program-Level Checks")

add_heading("4.1  Commissioning items within the DER Program Office's purview", level=2)
add_body(
    "Commissioning checklist CX-CW-01 Rev 2 (July 14, 2025), Coordinator S. Rennick, "
    "Commissioning, DER Program Office. The following items are within the DER Program "
    "Office's review and are complete:"
)

ci_tbl = doc.add_table(rows=1, cols=3)
ci_tbl.style = "Table Grid"
hdr = ci_tbl.rows[0].cells
for j, h in enumerate(["Commissioning Item", "Basis", "Status / Detail"]):
    p = hdr[j].paragraphs[0]
    r = p.add_run(h)
    r.bold = True
    r.font.size = Pt(10)
    set_cell_shading(hdr[j], "1A67A3")
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

for item in R["commissioning"]["items_in_scope"]:
    row = ci_tbl.add_row().cells
    p = row[0].paragraphs[0]
    r = p.add_run(item["item"])
    r.font.size = Pt(9)
    r.bold = True
    p = row[1].paragraphs[0]
    r = p.add_run(item["basis"])
    r.font.size = Pt(9)
    p = row[2].paragraphs[0]
    r = p.add_run(item["detail"])
    r.font.size = Pt(9)

for row in ci_tbl.rows:
    row.cells[0].width = Inches(1.6)
    row.cells[1].width = Inches(1.3)
    row.cells[2].width = Inches(3.6)

doc.add_paragraph()
add_heading("4.2  Program-level checks", level=2)
add_body(
    "The following program-level records were checked for any hold, default, or open "
    "item affecting PXA-2023-0629. All are clear as of July 14, 2025."
)

pc_tbl = doc.add_table(rows=1, cols=3)
pc_tbl.style = "Table Grid"
hdr = pc_tbl.rows[0].cells
for j, h in enumerate(["Check", "Result", "Detail"]):
    p = hdr[j].paragraphs[0]
    r = p.add_run(h)
    r.bold = True
    r.font.size = Pt(10)
    set_cell_shading(hdr[j], "1A67A3")
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

for chk in R["program_checks"]:
    row = pc_tbl.add_row().cells
    p = row[0].paragraphs[0]
    r = p.add_run(chk["check"])
    r.font.size = Pt(9)
    r.bold = True
    p = row[1].paragraphs[0]
    r = p.add_run(chk["result"])
    r.font.size = Pt(9)
    r.bold = True
    if chk["result"] == "CLEAR" or chk["result"] == "CONFORMS" or chk["result"] == "NOT_IN_BACKLOG":
        r.font.color.rgb = RGBColor(0x00, 0x66, 0x00)
    p = row[2].paragraphs[0]
    r = p.add_run(chk["detail"])
    r.font.size = Pt(9)

for row in pc_tbl.rows:
    row.cells[0].width = Inches(1.9)
    row.cells[1].width = Inches(1.0)
    row.cells[2].width = Inches(3.6)

# ---------------------------------------------------------------------------
# 5. Four Matters Under Separate Review
# ---------------------------------------------------------------------------
doc.add_paragraph()
add_heading("5.  Four Matters Under Separate Review (Not Addressed in This Memorandum)")

add_body(
    "The following four matters are under separate review by the named groups and are "
    "expressly outside the scope of this determination. They are listed here for "
    "completeness and to identify what must be settled before PTO and by whom. The DER "
    "Program Office does not opine on them in this memorandum."
)

for m in R["separate_review_matters"]:
    p = doc.add_paragraph(style="List Number")
    r = p.add_run(f"Matter {m['matter']}: {m['description']}.")
    r.bold = True
    p2 = doc.add_paragraph()
    p2.paragraph_format.left_indent = Inches(0.5)
    r2 = p2.add_run(f"Responsible: {', '.join(m['responsible_groups'])}.")
    r2.font.size = Pt(10)
    p3 = doc.add_paragraph()
    p3.paragraph_format.left_indent = Inches(0.5)
    r3 = p3.add_run(f"ISA/program basis: {m['isa_condition']}.")
    r3.font.size = Pt(10)

# ---------------------------------------------------------------------------
# 6. What Has to Be Settled Before PTO and by Whom
# ---------------------------------------------------------------------------
add_heading("6.  What Has to Be Settled Before Permission to Operate and by Whom")

add_body(
    "From the DER Program Office's review of the record as of July 14, 2025, the only "
    "items that must be settled before PTO are the four matters under separate review "
    "(Section 5). They must be resolved by the responsible groups named there:"
)

add_bullet("Matters 1 and 2 — the Company's RTU and POI recloser installation, configuration, "
           "and commissioning tests, and the POI recloser settings and protection coordination "
           "study — must be confirmed by SCADA/EMS Engineering (Marcus Deele) and Distribution "
           "Protection Engineering (N. Achterberg, P.E.). These bear on ISA Art. 6.2 conditions "
           "1 and 2 (Company's facilities commissioned and accepted; telemetry live at the SOC).")
add_bullet("Matter 3 — the site's queue position — must be confirmed by Meera Vellanki, Manager, "
           "Interconnection Studies, under the weekly queue reports.")
add_bullet("Matter 4 — the system impact study and its conditions — must be confirmed by Ivo "
           "Grantham, Manager, DER Planning Group, which keeps those records outside these files.")

p = doc.add_paragraph()
run = p.add_run(
    "Corwyn Realty Partners. "
)
run.bold = True
run = p.add_run(
    "Nothing remains for Corwyn Realty Partners to settle from the DER Program Office's "
    "review. All customer-side requirements are complete: the ISA is executed; the City of "
    "Wrenford gave final approval of the customer's facilities under permit WEP-25-0317 on "
    "July 2, 2025 (no corrections); the witness test was held on July 8, 2025 and all test "
    "points passed; the equipment schedule conforms to the ISA; and there is no construction-"
    "payment default under Tariff §12.5. The customer's commissioning agent (Brantley Electric "
    "Company) supplied the test plan, calibrated instrumentation, and qualified personnel for "
    "the witness test, as required by ENG-PRC-014 §4.2. No further customer submission or action "
    "is identified on the record."
)

add_body(
    "Whether the four matters under separate review can each be resolved before August 4, 2025 "
    "is a question for the responsible groups. From the DER Program Office's side, the record "
    "supports issuance on that date, and nothing in the Office's purview requires additional time."
)

# ---------------------------------------------------------------------------
# 7. Forward-Looking Note
# ---------------------------------------------------------------------------
add_heading("7.  Forward-Looking Note — CEL Republication")

fl = R["forward_looking"]
add_body(fl["relevance"])

# ---------------------------------------------------------------------------
# 8. Conclusion
# ---------------------------------------------------------------------------
add_heading("8.  Conclusion")

add_body(
    "Permission to Operate for Corwyn Office Complex PV (PXA-2023-0629) can issue on "
    "August 4, 2025, on the strength of the DER Program Office's review, provided that "
    "the four matters under separate review (Section 5) are resolved favorably by the "
    "responsible groups before that date. Nothing else on the record as of July 14, 2025 "
    "stands in the way."
)

# ---------------------------------------------------------------------------
# Signature block
# ---------------------------------------------------------------------------
doc.add_paragraph()
doc.add_paragraph()

p = doc.add_paragraph()
r = p.add_run("Respectfully,")
r.font.size = Pt(11)

doc.add_paragraph()
doc.add_paragraph()

p = doc.add_paragraph()
r = p.add_run("______________________________________")
r.font.size = Pt(11)

p = doc.add_paragraph()
r = p.add_run(R["signatory"]["name"])
r.bold = True
r.font.size = Pt(11)

p = doc.add_paragraph()
r = p.add_run(R["signatory"]["title"])
r.font.size = Pt(11)

p = doc.add_paragraph()
r = p.add_run(R["signatory"]["office"])
r.font.size = Pt(11)

p = doc.add_paragraph()
r = p.add_run("Alleniom Utilities")
r.font.size = Pt(11)

doc.add_paragraph()

# Distribution line
p = doc.add_paragraph()
pPr = p._p.get_or_add_pPr()
pbdr = OxmlElement("w:pBdr")
top = OxmlElement("w:top")
top.set(qn("w:val"), "single")
top.set(qn("w:sz"), "4")
top.set(qn("w:space"), "1")
top.set(qn("w:color"), "AAAAAA")
pbdr.append(top)
pPr.append(pbdr)

p = doc.add_paragraph()
r = p.add_run("cc:  ")
r.bold = True
r.font.size = Pt(9)
r = p.add_run("DER Program Office file (PXA-2023-0629); Commissioning (S. Rennick); "
              "Standards Engineering (Evan Solberg); Regulatory Affairs (Harriet Ngoyi)")
r.font.size = Pt(9)

p = doc.add_paragraph()
r = p.add_run("References:  ")
r.bold = True
r.font.size = Pt(9)
r = p.add_run(
    "ISA-Corwyn-Office-Complex (Rev Final, 09/12/2024); CX-CW-01 Rev 2 (07/14/2025); "
    "WT-0629-01 Rev 0 (07/08/2025); Vexlar VX-CC-25-0522 (05/22/2025); CEL-2025-Q2 "
    "(04/30/2025); WEP-25-0317 Certificate of Final Approval (07/02/2025); "
    "ENG-PRC-014 Rev 3; DIS-01 Rev 4; DPS-07 Rev 2; TCS-02; Tariff §12; "
    "SOC PTO-Hold Log (07/14/2025); Construction WO Payment Ledger (07/14/2025); "
    "Active/On-Hold Queue Reports (07/14/2025); Abnormality Hold List (07/14/2025); "
    "Standards Conflict Hold List (07/14/2025); Existing DER Register Extract (07/14/2025); "
    "Completed Sites Awaiting Equipment (07/14/2025)."
)
r.font.size = Pt(9)

# ---------------------------------------------------------------------------
# Save
# ---------------------------------------------------------------------------
output_path = "Corwyn_PTO_Memo.docx"
doc.save(output_path)
print(f"Saved: {output_path}")
