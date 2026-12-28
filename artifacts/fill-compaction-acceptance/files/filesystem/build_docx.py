#!/usr/bin/env python3
"""build_docx.py - Build the Thelbridge Materials Acceptance Record from the
house template, filling all content from results.json (single source of truth).
Output: /filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx
"""
import json, copy
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

R = json.load(open("/filesystem/results.json"))
TPL = "/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx"
OUT = "/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx"

doc = Document(TPL)
body = doc.element.body

# ---------- helpers ----------
def set_para_text(p, segments):
    """segments: list of (text, bold, italic). Clears existing runs."""
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    for text, bold, ital in segments:
        run = p.add_run(text)
        run.bold = bold
        run.italic = ital
        run.font.size = Pt(10.5)

def new_p_after(cursor, segments, size=10.5, space_after=6):
    """Insert a new paragraph after the lxml element `cursor`; return its element."""
    p_el = OxmlElement('w:p')
    # pPr: spacing
    pPr = OxmlElement('w:pPr')
    sp = OxmlElement('w:spacing'); sp.set(qn('w:after'), str(space_after)); sp.set(qn('w:line'),'240'); sp.set(qn('w:lineRule'),'auto')
    pPr.append(sp)
    p_el.append(pPr)
    cursor.addnext(p_el)
    from docx.text.paragraph import Paragraph
    p = Paragraph(p_el, doc)
    for text, bold, ital in segments:
        run = p.add_run(text)
        run.bold = bold
        run.italic = ital
        run.font.size = Pt(size)
    return p_el

def new_table_after(cursor, headers, rows, col_widths=None):
    """Create a table (appended at body end) then move it to after `cursor`."""
    n_cols = len(headers)
    tbl = doc.add_table(rows=1+len(rows), cols=n_cols)
    try:
        tbl.style = 'Table Grid'
    except Exception:
        pass
    # header row
    for j, h in enumerate(headers):
        c = tbl.rows[0].cells[j]
        c.paragraphs[0].text = ''
        run = c.paragraphs[0].add_run(h)
        run.bold = True
        run.font.size = Pt(9)
    # data rows
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            c = tbl.rows[i].cells[j]
            c.paragraphs[0].text = ''
            run = c.paragraphs[0].add_run(str(val))
            run.font.size = Pt(9)
    # move table element after cursor
    cursor.addnext(tbl._element)
    if col_widths:
        for j, w in enumerate(col_widths):
            for r in tbl.rows:
                r.cells[j].width = w
    return tbl._element

# ---------- locate & classify paragraphs ----------
paras = doc.paragraphs
def find_first(pred):
    for p in paras:
        if pred(p.text):
            return p
    raise RuntimeError("not found")

org_lines = {paras[0].text, paras[1].text, paras[2].text}
heading_texts = {"1.  PURPOSE","2.  DOCUMENTS REVIEWED","3.  BASIS OF REVIEW",
                 "4.  FINDINGS","5.  CONCLUSION AND RECOMMENDATION"}
sig_texts = {"Name","Title","Thelbridge Project Management Services - Owner's Representative","Date"}

keep_texts = org_lines | heading_texts | sig_texts
def is_header_label(t):
    return t.startswith("To:") or t.startswith("From:") or t.startswith("Date:") or t.startswith("Subject:")

# remove placeholder + empty paragraphs (keep org, headings, header labels, signature)
removed = 0
for p in list(doc.paragraphs):
    t = p.text
    if t in keep_texts:
        continue
    if is_header_label(t):
        continue
    # remove placeholders and empties
    p._element.getparent().remove(p._element)
    removed += 1

# ---------- fill header ----------
pTo = find_first(lambda t: t.startswith("To:"))
pFrom = find_first(lambda t: t.startswith("From:"))
pDate = find_first(lambda t: t.startswith("Date:"))
pSubj = find_first(lambda t: t.startswith("Subject:"))
set_para_text(pTo,   [("To:\t", True, False), ("Adrian Vance, Project Manager \u2014 Owner\u2019s Representative (Thelbridge Project Management Services)", False, False)])
set_para_text(pFrom, [("From:\t", True, False), ("Karen Tarbray, Materials / QA Reviewer (Thelbridge Project Management Services)", False, False)])
set_para_text(pDate, [("Date:\t", True, False), ("16 July 2026", False, False)])
set_para_text(pSubj, [("Subject:\t", True, False),
                      ("Materials Acceptance Record \u2014 Verification Register Item 054: Slab-on-Grade Fill Compaction, Block A, Lift 6 (Field Density Report SF-26-0708, Tests FD-14 through FD-17)", False, False)])

# ---------- fill signature ----------
pName = find_first(lambda t: t == "Name")
pTitle = find_first(lambda t: t == "Title")
pSigDate = find_first(lambda t: t == "Date")
set_para_text(pName, [("Name:\t", True, False), ("Karen Tarbray", False, False)])
set_para_text(pTitle, [("Title:\t", True, False), ("Materials / QA Reviewer \u2014 Owner\u2019s Representative", False, False)])
set_para_text(pSigDate, [("Date:\t", True, False), ("16 July 2026", False, False)])

# ---------- insert section content after each heading ----------
def heading(text):
    return find_first(lambda t: t == text)

ev = R["evaluation_governing_D1557"]["results"]
ev6 = R["evaluation_wrong_D698_crosscheck"]["results"]

# ---- 1. PURPOSE ----
c = heading("1.  PURPOSE")._element
purpose = [
 "This materials acceptance record closes Verification Register Item 054 (Materials) on the Thelbridge Review Comment and Verification Register for Package A, which is required by 07/20/2026. The determination required by the register is to accept or reject the slab-on-grade fill compaction represented by Tests FD-14 through FD-17 reported in Vantree Materials Testing Field Density Report SF-26-0708 (tested 07/08/2026, issued 07/09/2026), and to verify that those field density results are evaluated against the appropriate laboratory reference compaction standard for this fill, per Specification Section 31 20 00, Article 3.4.B.",
 "The work is the engineered structural fill placed beneath the Block A slab-on-grade pad, completed to finished grade El. 748.6 ft (Lift 6). This record states the acceptance basis and the limits it produces, what in the record establishes that basis for this fill, whether the testing performed and the results recorded are sufficient to support the determination, and what must be in hand before any permanent work is constructed on this fill.",
]
for t in purpose:
    c = new_p_after(c, [(t, False, False)])

# ---- 2. DOCUMENTS REVIEWED ----
c = heading("2.  DOCUMENTS REVIEWED")._element
docs = [
 "1.  Specification Section 31 20 00 \u2014 Earth Moving, Rev.3, issued 03/06/2026 (Calloway Braddock Structural Engineers, LLC).",
 "2.  Vantree Materials Testing, LLC \u2014 Field Density Report SF-26-0708, tested 07/08/2026, issued 07/09/2026 (2 pp.), ASTM D6938.",
 "3.  Vantree Materials Testing, LLC \u2014 Laboratory Compaction Characteristics, ASTM D1557 Method C, Report VMT-25-0918-P04, dated 09/18/2025 (governing Proctor, Larchwood Pit structural fill).",
 "4.  Vantree Materials Testing, LLC \u2014 Laboratory Compaction Characteristics, ASTM D698 Method A, Report VMT-2024-0403-P1B, dated 04/03/2024 (Phase 1 borrow-source characterization; the reference the field report actually used).",
 "5.  Rowan Bay Constructors, Inc. \u2014 Fill Placement and Grading Records, Block A Slab-on-Grade, Record No. RB-FPR-BA-2026, certified 07/09/2026.",
 "6.  Thelbridge Review Comment and Verification Register \u2014 Package A, Item 054 (assigned to K. Tarbray, 07/09/2026; required 07/20/2026).",
 "7.  R. Marlbeck (Thornbury State University) \u2014 \u201cWritten Verification Required Before Permanent Work,\u201d email directive dated 07/06/2026.",
 "8.  S. Kendrow (Rowan Bay Constructors) \u2014 Level-3 Pour Readiness Notification, email dated 07/14/2026.",
 "9.  RFI 079 (closed 10/10/2025) \u2014 approval of the stockpile north of Block C (Larchwood Pit) for reuse as Package A structural fill.",
]
for t in docs:
    c = new_p_after(c, [(t, False, False)])

# ---- 3. BASIS OF REVIEW ----
c = heading("3.  BASIS OF REVIEW")._element
basis = [
 "The acceptance basis is fixed by Specification Section 31 20 00 (Rev.3). The governing articles are: Article 1.2, under which ASTM D1557 is the governing laboratory reference for Package A structural fill and ASTM D698 is cited for historical borrow characterization only and is not the acceptance basis; Article 1.4.C, under which the maximum dry density and optimum moisture used as acceptance denominators must be those determined by ASTM D1557 Method C on the material actually placed at the test location; Article 2.1, which sets the structural-fill material, gradation, and laboratory characterization; Article 3.4.B, which states the acceptance criteria; Article 3.4.D, under which both the density and moisture criteria must be independently satisfied at each test location; and Article 3.7, which sets testing frequency and report content.",
 "Per Article 3.4.B, structural fill shall be compacted to a dry density of not less than 95% of the maximum dry density determined by ASTM D1557 Method C for the placed material, AND shall be placed at a moisture content within \u22121% to +2% of the optimum moisture from the same test. Both criteria must be satisfied at each test location. Field density is measured per ASTM D6938 (nuclear gauge, direct transmission) at one test per 5,000 sf per lift, and not fewer than three tests per lift (Articles 3.4.B and 3.7.A.1).",
]
for t in basis:
    c = new_p_after(c, [(t, False, False)])
c = new_p_after(c, [("What establishes this basis for the Block A fill:", True, False)])
estab = [
 "The governing laboratory reference for this fill is Vantree report VMT-25-0918-P04, ASTM D1557 Method C, performed on the Larchwood Pit structural fill (USCS SM/SW-SM; 9.4% passing the No. 200 sieve; non-plastic), yielding \u03b3d,max = 128.4 pcf and wopt = 9.2%. That report states that it supersedes any earlier Proctor result for Package A structural fill and that field compaction acceptance shall be evaluated against these values in accordance with Specification Section 31 20 00, Article 3.4.B. The Contractor\u2019s placement log (RB-FPR-BA-2026, Cover and Note 5) independently records the same governing Proctor \u2014 VMT-25-0918-P04, 128.4 pcf / 9.2% \u2014 and identifies the borrow as the stockpile north of Block C (Larchwood Pit), approved for reuse under RFI 079. The material characterized by VMT-25-0918-P04 is therefore the material actually placed, satisfying Articles 1.4.C and 2.1.D.",
]
for t in estab:
    c = new_p_after(c, [(t, False, False)])
c = new_p_after(c, [("Acceptance limits produced by this basis:", True, False)])
lim_headers = ["Parameter", "Governing value", "Acceptance limit produced"]
lim_rows = [
 ["Laboratory reference", "ASTM D1557 Method C (VMT-25-0918-P04, 09/18/2025)", "Governing denominator"],
 ["Maximum dry density, \u03b3d,max", "128.4 pcf", "\u2014"],
 ["Optimum moisture, wopt", "9.2%", "\u2014"],
 ["Minimum in-place dry density", "95% of \u03b3d,max", "\u2265 122.0 pcf (121.98)"],
 ["Moisture content window", "wopt \u22121% to +2%", "8.2% to 11.2%"],
 ["Field test method", "ASTM D6938, direct transmission", "\u2014"],
 ["Test frequency", "1 per 5,000 sf per lift; min 3/lift", "11,400 sf \u2192 3 required; 4 taken"],
]
c = new_table_after(c, lim_headers, lim_rows)
c = new_p_after(c, [("Both the density and moisture limits must be met independently at each test location; a test may not be accepted on density alone or on moisture alone (Article 3.4.D), and isolated failing tests may not be averaged with passing tests (Article 3.4.C.3).", False, False)])

# ---- 4. FINDINGS ----
c = heading("4.  FINDINGS")._element
findings = [
 ("Finding 1 \u2014 Field testing procedure and frequency were adequate. The four tests were performed per ASTM D6938 in direct-transmission mode at a 6-in probe depth using a Troxler 3440 gauge (S/N 34-047162) calibrated 02/06/2026, with a standard-count check performed on site the morning of testing. The pad plan area is 11,400 sf, so the required frequency is one test per 5,000 sf with a floor of three tests per lift; four tests were taken, so frequency is met. The report was issued within 24 hours of testing, and the in-place dry density and moisture were recorded at each location. (SF-26-0708 pp. 1\u20132; RB-FPR-BA-2026; Spec 3.4.B, 3.7.A.)"),
 ("Finding 2 \u2014 The report used the wrong laboratory reference. It evaluated percent compaction against ASTM D698 Method A, \u03b3d,max = 118.6 pcf, wopt = 12.1% (Vantree report VMT-2024-0403-P1B, dated 04/03/2024), which is a Phase 1 borrow-source characterization of a different material (Wexford Ridge silty clay, USCS CL-ML, 68% passing the No. 200 sieve, PI = 11 \u2014 not compliant structural fill). The governing reference for this fill is ASTM D1557 Method C, 128.4 pcf / 9.2% (VMT-25-0918-P04, 09/18/2025), which expressly supersedes earlier Proctor results. Using D698 as the acceptance denominator violates Articles 1.2, 1.4.C, 2.1.D, and 3.7.B/C. (SF-26-0708 p. 1 \u00a73; VMT-25-0918-P04; VMT-2024-0403-P1B.)"),
 ("Finding 3 \u2014 The report evaluated density only. It tabulated a density pass/fail and concluded the fill is \u201caccepted for density.\u201d Article 3.4.D expressly forbids accepting any test location on the basis of density alone, and Article 3.7.B requires each report to state the measured moisture, the moisture deviation from optimum, and a per-test accept/reject disposition against Article 3.4.B. None of these appears in the report. (SF-26-0708 pp. 1\u20132, \u00a7\u00a74\u20136; Spec 3.4.D, 3.7.B.)"),
 ("Finding 4 \u2014 Re-evaluation against the governing ASTM D1557 Method C denominators (128.4 pcf / 9.2%). All four tests satisfy the density criterion (\u2265 122.0 pcf), but FD-14 and FD-17 fail the moisture criterion (below 8.2%). FD-15 and FD-16 satisfy both criteria. The table below is computed from the in-place dry density and moisture recorded in SF-26-0708, re-normalized to the governing denominators."),
]
for t in findings:
    c = new_p_after(c, [(t, False, False)])
# Table A: governing D1557 evaluation
tA_headers = ["Test ID", "Grid", "Dry Density (pcf)", "Moisture (%)", "% Compaction (D1557)", "Moist. Dev. (%)", "Density", "Moisture", "Disposition"]
tA_rows = []
for r in ev:
    tA_rows.append([r["id"], r["grid"], f'{r["rho_d_pcf"]:.1f}', f'{r["w_pct"]:.1f}',
                    f'{r["pct_compaction"]:.1f}', f'{r["moisture_deviation_pct"]:+.1f}',
                    "PASS" if r["density_pass"] else "FAIL",
                    "PASS" if r["moisture_pass"] else "FAIL",
                    r["disposition"]])
c = new_table_after(c, tA_headers, tA_rows)
c = new_p_after(c, [("Table A \u2014 Tests FD-14 through FD-17 evaluated against the governing ASTM D1557 Method C reference (\u03b3d,max = 128.4 pcf, wopt = 9.2%). Density limit \u2265 122.0 pcf; moisture window 8.2% to 11.2%.", False, True)], size=9)
c = new_p_after(c, [("Finding 5 \u2014 Adversarial cross-check and internal inconsistency of the report. The same in-place data were also checked against the report\u2019s own (wrong) D698 reference (wopt = 12.1%, window 11.1% to 14.1%). On that basis every test\u2019s moisture (5.8% to 10.4%) falls below the window, so all four would fail moisture there as well. The report\u2019s \u201call PASS\u201d conclusion is therefore not supportable on any basis: it neither applied the governing D1557 reference nor evaluated the moisture criterion that its own reference would require. The percent-compaction values printed in the report (105.2, 104.1, 103.6, 106.3) reproduce exactly from the dry densities \u00f7 118.6, confirming the D698 denominators were used. (SF-26-0708 p. 2 tabulation; calc_model.py dual check, agreement within 0.03%.)", False, False)])
# Table B: D698 cross-check
tB_headers = ["Test ID", "% Compaction (as reported, D698)", "Moisture (%)", "Moist. Dev. vs D698 wopt 12.1%", "Moisture vs D698 window (11.1\u201314.1%)"]
tB_rows = []
for r in ev6:
    tB_rows.append([r["id"], f'{r["pct_compaction"]:.1f}', f'{r["w_pct"]:.1f}',
                    f'{r["moisture_deviation_pct"]:+.1f}',
                    "FAIL (below 11.1)" if not r["moisture_pass"] else "PASS"])
c = new_table_after(tA_headers and c, tB_headers, tB_rows)
c = new_p_after(c, [("Table B \u2014 Cross-check against the report\u2019s (wrong) D698 reference. All four moistures fall below the D698 window; the report nonetheless marked all four PASS on density alone.", False, True)], size=9)
c = new_p_after(c, [("Finding 6 \u2014 Placement execution is otherwise consistent with the specification. The placement log records the subgrade stripped to El. 745.0 and proof-rolled on 06/18/2026 with a loaded tandem-axle dump truck, with written acceptance issued by Thelbridge (memo TPM-26-063); a production test strip on 06/19/2026 (6 coverage passes of the CS56B smooth-drum with pneumatic follow-pass at 8-in loose lift) witnessed by Vantree and Thelbridge; 8-in loose lifts (\u2264 12-in allowed); and lift-by-lift testing with each lift accepted before the next was placed. The log itself correctly identifies the governing Proctor as D1557 (128.4 / 9.2); the error is isolated to the field density report\u2019s reference selection, not to the placement record. (RB-FPR-BA-2026 Cover and Notes 2\u20136; Spec 3.2, 3.3, 3.4.A, 1.6.B.)", False, False)])
c = new_p_after(c, [("Finding 7 \u2014 Sufficiency of the testing and record. The field testing as performed and the raw measurements recorded (in-place dry density and moisture at four locations) are sufficient to evaluate acceptance against the governing basis; the deficiency is in the report\u2019s reference selection and its density-only conclusion, not in the underlying data. Re-evaluation of the intact field data against the correct ASTM D1557 Method C denominators is therefore valid and controlling. What is not in hand is a report that applies the correct denominators, evaluates the moisture criterion, and states a per-test disposition \u2014 and rework/retest of the two failing locations. (SF-26-0708 tabulation; calc_model.py.)", False, False)])

# ---- 5. CONCLUSION AND RECOMMENDATION ----
c = heading("5.  CONCLUSION AND RECOMMENDATION")._element
c = new_p_after(c, [("DETERMINATION:  REJECTED.", True, False)])
c = new_p_after(c, [("The Block A slab-on-grade structural fill, Lift 6 (El. 748.6 ft), is not accepted as placed and reported. Evaluated against the governing ASTM D1557 Method C denominators (\u03b3d,max = 128.4 pcf, wopt = 9.2%), all four tests (FD-14 to FD-17) satisfy the density criterion (\u2265 122.0 pcf), but FD-14 (Grid B-3, w = 6.1%, deviation \u22123.1%) and FD-17 (Grid G-2, w = 5.8%, deviation \u22123.4%) fail the moisture criterion (below 8.2%). FD-15 and FD-16 satisfy both criteria. Because acceptance requires both criteria independently at each test location (Article 3.4.D) and isolated failures may not be averaged with passing tests (Article 3.4.C.3), two of four locations are non-conforming and the lift cannot be accepted.", False, False)])
c = new_p_after(c, [("The field density report\u2019s own conclusion (\u201call PASS,\u201d \u201caccepted for density\u201d) is invalid: it used the wrong, superseded laboratory reference for a different material and evaluated density only. The Contractor\u2019s 07/14/2026 pour-readiness notification, which relies on this report to assert the fill is compliant, is therefore not sustained.", False, False)])
c = new_p_after(c, [("Actions required before any permanent work is constructed on this fill:", True, False)])
actions = [
 "1.  Rework the FD-14 (Grid B-3) and FD-17 (Grid G-2) areas \u2014 scarify, moisture-condition to within 8.2% to 11.2%, and recompact (Article 3.4.C.1).",
 "2.  Retest the reworked areas by Vantree against the ASTM D1557 Method C denominators; both the density and moisture criteria must be satisfied at each retest location before the lift is accepted (Article 3.4.C.2).",
 "3.  Issue a corrected or supplementary field density report for Lift 6 evaluated against ASTM D1557 Method C (128.4 pcf / 9.2%), reporting for each test location the D1557 denominators, measured dry density, measured moisture, percent compaction, moisture deviation from optimum, and an accept/reject disposition against Article 3.4.B (Articles 3.7.B and 3.4.D).",
 "4.  Confirm that Lifts 1 through 5 (reports FDR-BA-01 to FDR-BA-05) were evaluated against the same governing D1557 denominators; any lift found to have used the wrong reference must be re-evaluated and, if non-conforming, reworked and retested.",
 "5.  Obtain written acceptance of the completed structural fill by Thelbridge (Owner\u2019s Representative Engineer) before the capillary break course or slab-on-grade construction is placed.",
 "6.  The 07/22/2026 permanent-work hold-point for work bearing on this fill is not released until the above are complete (Marlbeck directive 07/06/2026; Kendrow pour-readiness 07/14/2026).",
 "7.  Protect the accepted fill from disturbance, softening by precipitation, and freezing until covered by permanent construction (Article 3.8).",
]
for t in actions:
    c = new_p_after(c, [(t, False, False)])
c = new_p_after(c, [("This record closes Verification Register Item 054 with a REJECTED determination and the corrective actions above. Re-acceptance of the lift will require a subsequent acceptance record after the rework, retest, and corrected report are complete; until then the item is not cleared for the 07/20/2026 status requested by the Owner.", False, False)])

doc.save(OUT)
print("SAVED:", OUT)
import os
print("size:", os.path.getsize(OUT), "bytes")
