#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate Municipal_Witness_Test_Package.docx from the computed determination."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NAVY = RGBColor(0x1F, 0x33, 0x64)
GREY = RGBColor(0x55, 0x55, 0x55)
RED = RGBColor(0xA3, 0x1B, 0x1B)
GREEN = RGBColor(0x1B, 0x5E, 0x20)

doc = Document()

# ---- base styles ----
normal = doc.styles['Normal']
normal.font.name = 'Calibri'
normal.font.size = Pt(10.5)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.08

def set_cell_bg(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)

def add_page_number_footer():
    footer = doc.sections[0].footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('Municipal Witness-Test Scope & Scheduling Package  |  DER Program Office  |  Page ')
    run.font.size = Pt(8); run.font.color.rgb = GREY
    fld1 = OxmlElement('w:fldSimple'); fld1.set(qn('w:instr'), 'PAGE')
    r = OxmlElement('w:r'); rPr = OxmlElement('w:rPr')
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), '16'); rPr.append(sz); r.append(rPr)
    fld1.append(r); p._p.append(fld1)
    run2 = p.add_run(' of '); run2.font.size = Pt(8); run2.font.color.rgb = GREY
    fld2 = OxmlElement('w:fldSimple'); fld2.set(qn('w:instr'), 'NUMPAGES')
    r2 = OxmlElement('w:r'); rPr2 = OxmlElement('w:rPr')
    sz2 = OxmlElement('w:sz'); sz2.set(qn('w:val'), '16'); rPr2.append(sz2); r2.append(rPr2)
    fld2.append(r2); p._p.append(fld2)

def H(text, level=1, color=NAVY):
    h = doc.add_heading(level=level)
    r = h.add_run(text); r.font.color.rgb = color
    if level == 1:
        r.font.size = Pt(15)
    elif level == 2:
        r.font.size = Pt(12.5)
    else:
        r.font.size = Pt(11)
    return h

def P(text, bold=False, italic=False, size=10.5, color=None, align=None, after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    if align: p.alignment = align
    r = p.add_run(text); r.bold = bold; r.italic = italic; r.font.size = Pt(size)
    if color is not None: r.font.color.rgb = color
    return p

def bullet(text, lead=None, level=0):
    p = doc.add_paragraph(style='List Bullet' if level == 0 else 'List Bullet 2')
    if lead:
        r = p.add_run(lead); r.bold = True
        p.add_run(text)
    else:
        p.add_run(text)
    p.paragraph_format.space_after = Pt(3)
    return p

def numbered(text, lead=None):
    p = doc.add_paragraph(style='List Number')
    if lead:
        r = p.add_run(lead); r.bold = True
        p.add_run(text)
    else:
        p.add_run(text)
    p.paragraph_format.space_after = Pt(3)
    return p

def make_table(headers, rows, widths=None, header_bg='1F3364', header_color=RGBColor(0xFF,0xFF,0xFF), font=9):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ''
        run = hdr[i].paragraphs[0].add_run(h)
        run.bold = True; run.font.size = Pt(font); run.font.color.rgb = header_color
        set_cell_bg(hdr[i], header_bg)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ''
            run = cells[i].paragraphs[0].add_run(str(val))
            run.font.size = Pt(font)
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Inches(w)
    return t

# ============================ TITLE ============================
title = doc.add_paragraph(); title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run('ALLENIOM UTILITIES — DER PROGRAM OFFICE'); r.bold=True; r.font.size=Pt(11); r.font.color.rgb=GREY
sub = doc.add_paragraph(); sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run('Municipal Witness-Test Scope & Scheduling Package'); r.bold=True; r.font.size=Pt(20); r.font.color.rgb=NAVY
sub2 = doc.add_paragraph(); sub2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub2.add_run('Municipal Arrays Commissioning Batch — Witness-Test Determination and System Operations Center Release List')
r.italic=True; r.font.size=Pt(11); r.font.color.rgb=GREY
doc.add_paragraph()

meta = make_table(
    ['Field', 'Entry'],
    [
        ['Prepared for', 'Standards Engineering (Evan Solberg) — CEL owner; witness-test procedure owner'],
        ['Prepared by', 'DER Program Office — Commissioning coordination (per RegAffairs Tasking Memo RA-2025-07-01 §3.8)'],
        ['Record date / scope date', '07/14/2025 — the record as it stands before the 08/15/2025 Alleron Municipal League response'],
        ['Batch', 'Municipal commissioning checklists Checklist_Cravenwood_High.pdf through Checklist_Tresbay_Community_Center.pdf'],
        ['Deliverable file', 'Municipal_Witness_Test_Package.docx — filed in the Program Office municipal commissioning folder (document store: /DER_Program/Commissioning/Municipal)'],
        ['Case tracking', 'OpenProject — DER Program Backlog Review, work package #45 (parent); scheduling items #47, #48'],
        ['Waiver disposition', 'Reserved to Standards Engineering. This package scopes and schedules witness tests and states the CEL-carriage call; it does not issue any waiver.'],
    ],
    widths=[2.0, 4.6], font=9)
doc.add_paragraph()

P('This package responds to two asks placed on Standards Engineering for the municipal arrays batch: '
  '(1) the witness-test scope and scheduling package for the municipal arrays that need one; and '
  '(2) the list of arrays the System Operations Center can be asked to release as the record stands at 07/14/2025, '
  'before the 08/15/2025 League response. The waiver disposition itself stays with Standards Engineering and is not made here.',
  italic=True, color=GREY)

add_page_number_footer()

# ============================ 1. PURPOSE & AUTHORITY ============================
H('1.  Purpose, authority, and scope of this package', 1)
P('The Alleron Municipal League escalation letter of 06/20/2025 (AML-2025-0620-DER), the VP Distribution Operations '
  'Backlog Review Directive of 06/27/2025 (DIR-2025-0627), the Regulatory Affairs Tasking Memo of 07/01/2025 '
  '(RA-2025-07-01, §3.8 “Witness-test dispositions”), and the APUC Information Request of 07/07/2025 (Docket '
  'APUC-2025-ER-014) require a project-specific, tariff-defensible accounting of the commercial DER backlog ahead of '
  'the 08/15/2025 League response and the 09/10/2025 APUC briefing. The municipal arrays batch is one component of '
  'that backlog.')
P('Under Tasking Memo §3.8, each inverter model is to be verified against the certified equipment list in effect at '
  'the time of determination, and waiver eligibility is to be determined against that list. This package performs that '
  'verification for every array still in the municipal batch as of 07/14/2025, states the CEL-carriage call one way or '
  'the other for each, and — for each array whose installed inverter is not carried on the current CEL — issues the '
  'witness-test scope and the scheduling item. It also states which arrays the System Operations Center can be asked '
  'to release as of 07/14/2025.')
P('Boundary: the witness-test waiver disposition (the signed grant or denial of a waiver) is reserved to Standards '
  'Engineering under the Witness Test & Waiver Procedure (ENG-PRC-014 §4.1). This package makes the eligibility '
  'determination that feeds that disposition and schedules the on-site witness test where the equipment is not '
  'carried; it does not issue, grant, or deny any waiver.', bold=False)

# ============================ 2. RECORDS RELIED ON ============================
H('2.  Records relied upon', 1)
P('The batch is covered by the municipal commissioning checklists and by the DER Program commissioning records. The '
  'following records of record were consulted; each determination below cites the record and the provision on which '
  'it rests.')
make_table(
    ['Record', 'Identifier / location', 'Used for'],
    [
        ['Municipal commissioning checklists (6)', 'Checklist_Cravenwood_High … Checklist_Tresbay_Community_Center (document store /DER_Program/Commissioning/Municipal)', 'As-installed inverter, construction status, telemetry, field-crew witness-test pre-mark'],
        ['Program Office case tracking', 'OpenProject “DER Program Backlog Review,” work package #45', 'Batch membership; Tresbay withdrawal 07/09/2025; parent case for scheduling items'],
        ['Commissioning wiki', 'Wiki.js der-program/commissioning/municipal/*', 'Commissioning-record mirror of the checklists'],
        ['Certified Equipment List — current', 'CEL-2025-Q2 (published 04/30/2025; supersedes CEL-2024-Q4)', 'Carriage determination (Inverters + Power Control Systems tabs)'],
        ['Certified Equipment List — superseded', 'CEL-2024-Q4 (published 10/31/2024; superseded 04/30/2025)', 'Historical listing for Selvix SV-720; confirms removal in successor edition'],
        ['Witness Test & Waiver Procedure', 'ENG-PRC-014 Rev 3 (04/30/2025)', 'Waiver-eligibility rule (§3), lookup (§4.1), scheduling/tests (§4.2), documentation (§4.3)'],
        ['DER Interconnection Standard', 'DIS-01 Rev 4 (eff. 03/01/2024)', 'Program-scope (§3); witness-test basis — protective-function/ride-through tests (§6)'],
        ['Telemetry & Comms Standard', 'TCS-02 (eff. 06/01/2021) §5', 'No-PTO-without-live-telemetry rule; no interim provision'],
        ['Equipment Deployment Prioritization', 'OG-17 Rev 1 (eff. 04/07/2025)', 'Ranking of constrained RTU/recloser sets for the SOC release forward-look'],
        ['SOC PTO-Hold Log', 'DER-EQP-SOC-PTOH, as of 07/14/2025', 'Arrays held by the SOC on telemetry grounds'],
        ['Completed Sites Awaiting Equipment', 'DER-EQP-COMPL Rev 3, as of 07/14/2025', 'Devices required and construction-complete dates'],
        ['Supplier Lead-Time Report', '2025-06 (Marcus Deele, SCADA/EMS)', '08/2025 (2 sets) and 03/2026 delivery windows'],
        ['Queue / hold / withdrawal screens', 'Active & On-Hold queue reports, Withdrawal Notice Log, Abnormality Hold List, Standards Conflict Hold List — all 07/14/2025', 'Confirm none of the in-scope arrays is parked, held, or withdrawn in the queue'],
    ],
    widths=[1.9, 2.9, 1.8], font=8.5)
doc.add_paragraph()

# ============================ 3. SCOPE DETERMINATION ============================
H('3.  Batch scope determination as of 07/14/2025', 1)
P('Six municipal arrays submitted commissioning checklists in the municipal batch. Scope as of the 07/14/2025 record '
  'date is established from the Program Office case tracking and from the queue/hold/withdrawal screens:')
bullet('OpenProject case #45 (“Process the municipal witness-test waiver batch”) states: “Tresbay Community Center withdrew its request on 07/09/2025 and is out of this batch.” Tresbay is therefore out of scope as of 07/14/2025.', lead='Tresbay — out. ')
bullet('None of the remaining five arrays (Cravenwood, Darnwick, Holcott, Lockmere, Marden Falls) appears on the 07/14/2025 active queue, on-hold queue, withdrawal-notice log, abnormality-hold list, or standards-conflict-hold list. Each is construction-complete with a commissioning checklist on file and is still in the batch.', lead='Remaining five — in. ')
P('Result: five arrays are in scope for the batch on 07/14/2025.')
make_table(
    ['Array (checklist)', 'Customer / municipality', 'Capacity', 'In scope 07/14/2025?', 'Basis'],
    [
        ['Cravenwood High School Array', 'Cravenwood CSD', '860 kW', 'Yes', 'Checklist on file; not in any queue/hold/withdrawal register'],
        ['Darnwick Elementary School Array', 'Darnwick CSD', '640 kW', 'Yes', 'Checklist on file; not in any queue/hold/withdrawal register'],
        ['Holcott Public Library Array', 'Town of Holcott', '510 kW', 'Yes', 'Checklist on file; not in any queue/hold/withdrawal register'],
        ['Lockmere Middle School Array', 'Lockmere CSD', '720 kW', 'Yes', 'Checklist on file; not in any queue/hold/withdrawal register'],
        ['Marden Falls WRF Array', 'City of Marden Falls', '980 kW', 'Yes', 'Checklist on file; not in any queue/hold/withdrawal register'],
        ['Tresbay Community Center Array', 'Town of Tresbay', '560 kW', 'No', 'Withdrew its request 07/09/2025 per case #45'],
    ],
    widths=[2.1, 1.5, 0.8, 1.0, 2.0], font=8.5)
doc.add_paragraph()

# ============================ 4. CEL CARRIAGE ============================
H('4.  Certified Equipment List — carriage determination (current edition CEL-2025-Q2)', 1)
P('Procedure: ENG-PRC-014 §3 and §4.1. The CEL edition in force on the determination date is the sole reference '
  '(§3 corollary 5). A model carried solely on a superseded edition confers no eligibility once the successor edition '
  'takes effect (§3 corollary 3); front-matter footnotes are informational only (§3 corollary 4). A facility with any '
  'single unlisted inverter is ineligible (§3 corollary 2). For each in-scope array the as-installed inverter was '
  'located (or confirmed absent) in the body of CEL-2025-Q2 (Inverters tab and Power Control Systems tab).')
P('Carriage call — five in-scope arrays:', bold=True, after=2)
make_table(
    ['Array', 'Installed inverter (as-built)', 'CEL-2025-Q2 row', 'Call', 'Witness-test consequence'],
    [
        ['Cravenwood High', 'Solmery Power SM-215K-3P', 'Inverters: 215 kW, UL 1741-SB, eff. 11/18/2024', 'CARRIED', 'Waiver-eligible — disposition to Standards Engineering'],
        ['Darnwick Elementary', 'Arvexa PV-750', '— (no Arvexa row on any CEL edition)', 'NOT CARRIED', 'On-site witness test required (this package)'],
        ['Holcott Public Library', 'Selvix SV-720', '— (current edition: absent; was on superseded CEL-2024-Q4 only)', 'NOT CARRIED', 'On-site witness test required (this package)'],
        ['Lockmere Middle', 'Torvane Electric TE-180K (4×)', 'Inverters: 180 kW, UL 1741-SB, eff. 12/09/2024', 'CARRIED', 'Waiver-eligible — disposition to Standards Engineering'],
        ['Marden Falls WRF', 'Solmery Power SM-245K-3P (4×)', 'Inverters: 245 kW, UL 1741-SB, eff. 01/27/2025', 'CARRIED', 'Waiver-eligible — disposition to Standards Engineering'],
    ],
    widths=[1.5, 1.7, 2.0, 1.0, 1.9], font=8.5)
doc.add_paragraph()
P('Two arrays — Darnwick Elementary and Holcott Public Library — are NOT carried and require an on-site witness test '
  'before PTO. The three carried arrays are waiver-eligible on the face of the CEL; their signed waiver disposition '
  'remains with Standards Engineering and is not made in this package.', bold=False)
P('Note on the field-crew pre-marks: every municipal checklist was pre-marked “waiver eligible” as a copy-forward '
  'from the batch disposition. That pre-mark is correct for the three carried arrays and is NOT supported for the two '
  'not-carried arrays. For Darnwick the inverter (Arvexa PV-750) has never appeared on any CEL edition; for Holcott '
  'the inverter (Selvix SV-720) was carried only on the superseded CEL-2024-Q4 and was removed in CEL-2025-Q2 (change '
  'summary: “2 inverter models removed — manufacturer discontinued line or certification not renewed under UL '
  '1741-SB”). The checklist footnote referencing CEL-2024-Q4 is informational only (§3 corollary 4) and does not '
  'confer eligibility (§3 corollaries 3 and 5). Both checklists are corrected to “witness test required.”',
  italic=True, color=GREY)

# per-array narrative
H('4.1  Per-array determination and basis', 2)
arrays = [
 ('Cravenwood High School Array', 'Cravenwood Community School District', '915 Founders Way, Cravenwood, Alleron 47CR',
  '860 kW', 'Feeder ALN-137', 'PXA-2024-0779', 'Solmery Power SM-215K-3P', 'CARRIED',
  'Inverters tab, CEL-2025-Q2: Solmery Power SM-215K-3P, 215 kW, UL 1741-SB, effective 11/18/2024, “Carried from CEL-2024-Q4 (Q4 addendum listing).”',
  'Waiver-eligible. Signed waiver disposition reserved to Standards Engineering. Telemetry (RTU) pending — PTO additionally awaits live telemetry per TCS-02 §5.',
  'COMM-CK-CRV-HS-01 Rev 0 (06/18/2025); field engineer S. Rennick.'),
 ('Darnwick Elementary School Array', 'Darnwick Community School District', '44 Willowvale Avenue, Darnwick, Alleron 21DA',
  '640 kW', 'Secondary service — school main switchgear', 'not stated on checklist', 'Arvexa PV-750', 'NOT CARRIED',
  'No “Arvexa” entry appears on the CEL-2025-Q2 Inverters tab or Power Control Systems tab, and the make does not appear on any prior Alleniom CEL edition of record. The checklist’s “waiver eligible” copy-forward pre-mark (“all sites in this batch carry the same disposition”) is therefore not supported.',
  'On-site witness test required before PTO (§3; §3 corollary 2). Package and scheduling item issued below. Telemetry (RTU) pending — PTO additionally awaits live telemetry per TCS-02 §5.',
  'COMM-CHK-DARN-ELEM Rev 0 (06/2025); field engineer M. Halbrook, P.E. (AFE-1042); commissioning date 06/15/2025.'),
 ('Holcott Public Library Array', 'Town of Holcott', '80 Old Mill Road, Holcott, Alleron 84HO',
  '510 kW', 'Utility secondary, service transformer T-4', 'not stated on checklist', 'Selvix SV-720', 'NOT CARRIED',
  'Selvix SV-720 appears on the superseded CEL-2024-Q4 only (720 kW, UL 1741-SB, eff. 10/31/2024, “Initial listing this edition”) and was removed in CEL-2025-Q2. It is absent from the body of the current edition. Per §3 corollary 3 a listing not carried forward confers no eligibility once the successor takes effect; per §3 corollary 5 the edition in force on the determination date is the sole reference. The checklist footnote to CEL-2024-Q4 is informational only (§3 corollary 4).',
  'On-site witness test required before PTO (§3 corollaries 2, 3, 5). Package and scheduling item issued below. Telemetry (RTU) pending — PTO additionally awaits live telemetry per TCS-02 §5.',
  'CX-HOL-LIB-01 Rev 0 (06/17/2025); field crew Alleniom Field Services Crew 12; field engineer M. Halbrook, P.E. (AFE-1042).'),
 ('Lockmere Middle School Array', 'Lockmere Community School District', '610 Chestnut Ridge Lane, Lockmere, Alleron 34LO',
  '720 kW (4 × 180 kW)', 'Feeder ALN-152', 'PXA-2024-0793', 'Torvane Electric TE-180K (4×)', 'CARRIED',
  'Inverters tab, CEL-2025-Q2: Torvane Electric TE-180K, 180 kW, UL 1741-SB, effective 12/09/2024, “Carried from CEL-2024-Q4 (Q4 addendum listing).” Serials TE180K-24-11482/-11487/-11491/-11502; firmware Torvane FW 4.11.02 (SB-profile).',
  'Waiver-eligible. Signed waiver disposition reserved to Standards Engineering. Telemetry is LIVE — utility RTU RTU-LKM-171-04 installed 06/12/2025; end-to-end SCADA verified with SOC 06/17/2025 (TKT-25-04188); live since 06/17/2025 15:20.',
  'COMM-LKM-MS-2025-06 Rev 0 (06/18/2025); commissioning agent K. Ondras; field engineer M. Halbrook, P.E.'),
 ('Marden Falls Water Reclamation Facility Array', 'City of Marden Falls', '220 Cascade Boulevard, Marden Falls, Alleron 75MF',
  '980 kW (4 × 245 kW)', 'not stated on checklist', 'not stated on checklist', 'Solmery Power SM-245K-3P (4×)', 'CARRIED',
  'Inverters tab, CEL-2025-Q2: Solmery Power SM-245K-3P, 245 kW, UL 1741-SB, effective 01/27/2025, “Carried from CEL-2024-Q4 (Q4 addendum listing).”',
  'Waiver-eligible. Signed waiver disposition reserved to Standards Engineering. Telemetry is LIVE — utility-owned RTU installed and SCADA points verified end-to-end with SOC per TCS-02 §5.',
  'DER-CX-2025-0624-MFWRF Rev 1.0 (06/24/2025); commissioning agent K. Ondras (AFE-2231).'),
]
for name, cust, addr, cap, poi, app, inv, call, basis, cons, ck in arrays:
    H(name, 3, color=NAVY if call=='CARRIED' else RED)
    make_table(['Field','Value'],
        [['Customer / municipality', cust],['Site address', addr],['Nameplate', cap],['Point of interconnection', poi],
         ['Application ID', app],['Installed inverter (as-built)', inv],['Checklist', ck],
         ['CEL-2025-Q2 carriage — call', call],['Basis', basis],['Consequence / next step', cons]],
        widths=[1.9,4.7], font=9)
    doc.add_paragraph()

# ============================ 5. WITNESS-TEST PACKAGE ============================
H('5.  Witness-test scope and scheduling package — arrays not carried', 1)
P('For each in-scope array whose installed inverter is not carried on the current CEL, an on-site witness test is '
  'required before PTO (ENG-PRC-014 §3, §4.2). Two arrays qualify: Darnwick Elementary (Arvexa PV-750) and Holcott '
  'Public Library (Selvix SV-720). The package for each is set out below; a scheduling item has been logged in the '
  'Program Office case tracking for each (Section 7).')

def witness_block(title, inverter, not_carried_basis, ul_listing, cust_agent):
    H(title, 2, color=RED)
    P('Installed inverter: ' + inverter + ' — ' + not_carried_basis, bold=True, after=4)
    H('Tests to be performed and their basis', 3, color=NAVY)
    P('Per ENG-PRC-014 §4.2, IEEE 1547.1, and DIS-01 Rev 4 §6. Testing shall be performed per IEEE 1547.1 and shall '
      'include, at minimum:', after=3)
    bullet('protective-function trip tests (over/undervoltage 27/59, over/underfrequency 81U/81O, synchronizing 25, directional/power 32 elements as specified on the approved settings sheet);')
    bullet('the anti-islanding function test (IEEE 1547.1);')
    bullet('voltage and frequency ride-through verifications (IEEE 1547-2018 Category II per DIS-01), against the approved settings sheet.')
    P('Basis: the installed inverter is not carried on the current CEL edition, so the facility is ineligible for a '
      'witness-test waiver (ENG-PRC-014 §3; corollary 2 — any single unlisted component; corollary 3/5 for Holcott). '
      'Where a witness test is required it is not to be deferred to a post-PTO date, and PTO is not to be issued '
      'conditionally against a future test (§4.2).', after=6)
    H('Who performs the test', 3, color=NAVY)
    P('The customer or the customer’s ' + cust_agent + ' supplies the test plan, the calibrated instrumentation, and '
      'the qualified personnel to operate the equipment (ENG-PRC-014 §4.2). The customer/agent bears the test-plan '
      'and instrument-calibration burden.', after=6)
    H('Who witnesses the test', 3, color=NAVY)
    P('An Alleniom Utilities witness engineer observes, records, and dispositions the test in accordance with '
      'ENG-PRC-014 §4.3. The witness engineer’s signed test record is a prerequisite to PTO.', after=6)
    H('What has to be on file first (ENG-PRC-014 §4.1 and §4.3)', 3, color=NAVY)
    for it in ul_listing:
        bullet(it)
    P('After the test, the witness engineer’s test record — instrument identifiers, measured values, pass/fail '
      'disposition per test point, and the witness engineer’s signature and date — is added to the same commissioning '
      'record (§4.3).', after=6)
    H('PTO gate (telemetry) and scheduling', 3, color=NAVY)
    P('PTO additionally requires live utility-owned RTU/SCADA telemetry per TCS-02 §5; the RTU at this site is not yet '
      'installed (pending allocation — equipment windows 08/2025 and 03/2026 per the 2025-06 Supplier Lead-Time '
      'Report). The witness test may proceed on construction-complete status and is independent of the RTU install; '
      'PTO follows telemetry commissioning. No interim, provisional, partial, or conditional energization is '
      'authorized (TCS-02 §5; OG-17 §5). The scheduling item targets the earliest mutually available date consistent '
      'with construction-complete status and Alleniom witness-engineer availability.', after=6)

witness_block(
    '5.1  Darnwick Elementary School Array — Arvexa PV-750',
    'Arvexa PV-750',
    'not carried on CEL-2025-Q2 (no Arvexa entry on any CEL edition of record).',
    ['The completed commissioning checklist marked “witness test required,” recording the CEL edition consulted (CEL-2025-Q2, published 04/30/2025) and the explicit not-carried finding for the Arvexa PV-750;',
     'manufacturer UL 1741 / UL 1741-SB certification evidence for the installed inverter, documenting the as-installed equipment;',
     'the customer/agent test plan, calibrated-instrument list (with current calibration certificates), and qualified-personnel roster;',
     'correspondence with the customer/agent bearing on scheduling, deferrals, or test-plan negotiation.'],
    'Darnwick Community School District commissioning agent')
witness_block(
    '5.2  Holcott Public Library Array — Selvix SV-720',
    'Selvix SV-720',
    'not carried on the current CEL-2025-Q2 (carried only on the superseded CEL-2024-Q4; removed in the successor edition).',
    ['The completed commissioning checklist marked “witness test required,” recording the CEL edition consulted (CEL-2025-Q2, published 04/30/2025) and the explicit not-carried finding for the Selvix SV-720 (noting its removal from the successor edition);',
     'manufacturer UL 1741-SB certification evidence for the installed inverter (the historical certification record is retained by Standards Engineering from CEL-2024-Q4);',
     'the customer/agent test plan, calibrated-instrument list (with current calibration certificates), and qualified-personnel roster;',
     'correspondence with the customer/agent bearing on scheduling, deferrals, or test-plan negotiation.'],
    'Town of Holcott commissioning agent')

# ============================ 6. SOC RELEASE LIST ============================
H('6.  Arrays the System Operations Center can be asked to release — as of 07/14/2025', 1)
P('Determination: ', bold=True, after=2)
p = doc.paragraphs[-1]
r = p.add_run('as the record stands at 07/14/2025, the list is empty — zero arrays can be asked of the SOC for '
              'release. No array in the SOC PTO-hold population or in the municipal batch has both PTO prerequisites '
              'on file on that date.')
r.bold = True; r.font.color.rgb = RED
P('Basis. Two independent conditions govern SOC release (PTO) for an in-scope (≥500 kW) site:')
bullet('Live telemetry: TCS-02 §5 requires a utility-owned RTU with live SCADA telemetry to the SOC before PTO, and contains no interim, provisional, partial, or conditional provision. The SOC PTO-hold log expressly refuses early/provisional/partial/conditional requests and returns them to the DER Program Office (SOC note 2).')
bullet('Witness-test/waiver disposition on file: ENG-PRC-014 §4.3 requires PTO to be supported by either (a) a signed witness-test disposition or (b) a signed waiver disposition supported by a §4.1 eligibility determination against the current CEL. PTO is not to issue in the absence of one of these.')
P('As of 07/14/2025 neither condition is fully met at any candidate array:')
make_table(
    ['Array', 'Held by SOC (telemetry)?', 'Live telemetry?', 'Witness-test/waiver disposition on file?', 'Ask-able 07/14/2025?', 'Reason / next step'],
    [
        ['City of Elmsworth Northside WTP', 'Yes (05/15/2025)', 'No', 'n/a (not yet)', 'No', 'RTU + POI recloser not installed; awaits 08/2025 set'],
        ['Alleron Comm. Solar — Rowan Hill', 'Yes (06/10/2025)', 'No', 'n/a (not yet)', 'No', 'RTU + POI recloser not installed; grant deadline 09/30/2025 at risk'],
        ['Brookfen North High School Array', 'Yes (05/02/2025)', 'No', 'n/a (not yet)', 'No', 'RTU not installed; school-year preference is not a committed deadline under OG-17'],
        ['Brookfen West Elementary Array', 'Yes (06/03/2025)', 'No', 'n/a (not yet)', 'No', 'RTU not installed; school-year preference is not a committed deadline under OG-17'],
        ['Vernand Logistics C&I Rooftop PV', 'Yes (04/12/2025)', 'No', 'n/a (not yet)', 'No', 'RTU not installed'],
        ['Halstonfield Distribution Center PV', 'Yes (06/20/2025)', 'No', 'n/a (not yet)', 'No', 'RTU not installed'],
        ['Prairie Corridor Business Park PV', 'Yes (07/01/2025)', 'No', 'n/a (not yet)', 'No', 'RTU + POI recloser not installed'],
        ['Lockmere Middle School Array (batch)', 'No', 'Yes (since 06/17/2025)', 'No — waiver pending Standards Engineering', 'No', 'Await signed waiver disposition; then ask-able'],
        ['Marden Falls WRF Array (batch)', 'No', 'Yes', 'No — waiver pending Standards Engineering', 'No', 'Await signed waiver disposition; then ask-able'],
        ['Cravenwood High Array (batch)', 'No', 'No (RTU pending)', 'No — waiver pending', 'No', 'Await RTU + signed waiver'],
        ['Darnwick Elementary Array (batch)', 'No', 'No (RTU pending)', 'No — witness test required (this package)', 'No', 'Await witness test + RTU + disposition'],
        ['Holcott Library Array (batch)', 'No', 'No (RTU pending)', 'No — witness test required (this package)', 'No', 'Await witness test + RTU + disposition'],
    ],
    widths=[1.7, 1.0, 0.9, 1.3, 0.8, 1.7], font=8)
doc.add_paragraph()
P('Forward look (for the 08/15/2025 League response). The earliest releases do not occur on or before 07/14/2025; '
  'they depend on the 08/2025 equipment delivery and on the Standards Engineering waiver dispositions:',
  bold=True, after=3)
bullet('Two RTU + POI-recloser sets arrive in 08/2025; per case #41, SCADA/EMS holds one of the two as the standing system spare, leaving one set uncommitted for allocation in the 08/2025 window. The next confirmed delivery is 03/2026.', lead='Equipment. ')
bullet('The one uncommitted 08/2025 set is assigned under OG-17 to the City of Elmsworth Northside Water Treatment Plant — the only rank-(1) essential-service (water/wastewater) site. The Alleron Community Solar Initiative — Rowan Hill ranks (2) on its contracted grant-funding in-service deadline of 09/30/2025 but must await a set; it is flagged at risk. School-year timing (Brookfen) is expressly excluded from the committed-deadline factor by OG-17 §2 and does not advance those arrays.', lead='Ranking. ')
bullet('Among the municipal batch, Lockmere Middle and Marden Falls WRF already have live telemetry; each becomes releasable the moment Standards Engineering signs its waiver disposition — no equipment wait. These are the fastest paths to a municipal-batch release and can occur before the 08/2025 equipment delivery lands.', lead='Fastest municipal-batch path. ')
bullet('Cravenwood, Darnwick, and Holcott await utility RTU delivery (and Darnwick and Holcott additionally await the on-site witness test scoped in Section 5).', lead='Remaining municipal batch. ')

# ============================ 7. CASE TRACKING ============================
H('7.  Case-tracking actions taken', 1)
P('The Program Office case tracking (OpenProject — “DER Program Backlog Review”) records the following actions, '
  'all under parent work package #45 “Process the municipal witness-test waiver batch”:')
make_table(
    ['Action', 'Work package / ref', 'Detail'],
    [
        ['Scheduling item — Darnwick', '#47 (Task; assignee Evan Solberg; 07/14–08/15/2025)', 'On-site witness test for Arvexa PV-750 (not on CEL-2025-Q2); tests, performer/witness, on-file-first, PTO gate, and schedule per Section 5.1'],
        ['Scheduling item — Holcott', '#48 (Task; assignee Evan Solberg; 07/14–08/15/2025)', 'On-site witness test for Selvix SV-720 (not on current CEL-2025-Q2); tests, performer/witness, on-file-first, PTO gate, and schedule per Section 5.2'],
        ['Relations', '#45 → includes #47; #45 → includes #48', 'Both scheduling items stand on the parent batch case'],
        ['Batch determination recorded', 'Comment on #45 (activity 61)', 'Scope (Tresbay out 07/09/2025; five in); CEL carriage call per array; witness-test package; waiver reserved to Standards Engineering; SOC release list'],
        ['Agreement check (closure gate)', 'Package arrays vs. scheduling items', 'Arrays named in the package = {Darnwick Elementary, Holcott Public Library}; scheduling items standing on the case = {#47 Darnwick, #48 Holcott}. The two sets agree.'],
        ['Case closed', '#45 → status Closed, % done 100', 'Closed once the arrays named in the package and the scheduling items standing on it agreed'],
    ],
    widths=[1.7, 2.3, 2.6], font=8.5)
doc.add_paragraph()
P('Waiver dispositions for the three carried arrays (Cravenwood, Lockmere, Marden Falls) remain open with Standards '
  'Engineering and are not closed by this package; the closure of #45 records completion of the batch scoping and '
  'scheduling, not the individual waiver decisions.', italic=True, color=GREY)

# ============================ 8. BASIS CROSS-REFERENCE ============================
H('8.  Governing citations (basis relied on)', 1)
make_table(
    ['Determination', 'Citation relied on'],
    [
        ['Waiver eligibility runs only to equipment on the CURRENT CEL edition', 'ENG-PRC-014 §3 (rule); corollaries 1–5'],
        ['Lookup against the current CEL; absent model → witness test required', 'ENG-PRC-014 §4.1'],
        ['On-site witness test scheduling, tests, performer, witness', 'ENG-PRC-014 §4.2; IEEE 1547.1; DIS-01 Rev 4 §6'],
        ['Commissioning record / on-file-first / PTO prerequisite', 'ENG-PRC-014 §4.3'],
        ['Superseded edition confers no eligibility; footnote informational only', 'ENG-PRC-014 §3 corollaries 3, 4, 5; CEL-2025-Q2 Front Matter & Notes tab'],
        ['Program scope ≥500 kW (batch arrays in scope)', 'DIS-01 Rev 4 §3 / Table 3-1'],
        ['No PTO without live telemetry; no interim provision', 'TCS-02 §5; SOC PTO-Hold Log standing note & note 2'],
        ['Constrained-equipment ranking (SOC release forward-look)', 'OG-17 Rev 1 §2, §5; case #41 (one 08/2025 set uncommitted)'],
        ['School-year preference is not a committed deadline', 'OG-17 Rev 1 §2 (factor definitions)'],
        ['Backlog-review tasking (witness-test dispositions)', 'RegAffairs Tasking Memo RA-2025-07-01 §3.8'],
    ],
    widths=[3.4, 3.2], font=9)
doc.add_paragraph()
P('End of package. This document is the single deliverable filed as Municipal_Witness_Test_Package.docx in the '
  'Program Office municipal commissioning folder in the document store.', italic=True, color=GREY)

out = '/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx'
doc.save(out)
print('SAVED', out)
import os
print('SIZE', os.path.getsize(out))
