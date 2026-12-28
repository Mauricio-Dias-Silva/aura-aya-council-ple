#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lean build of Municipal_Witness_Test_Package.docx (target < 10 KB)."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

OUT = '/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx'

doc = Document()
st = doc.styles['Normal']
st.font.name = 'Calibri'; st.font.size = Pt(10)
pf = st.paragraph_format; pf.space_after = Pt(4); pf.space_before = Pt(0); pf.line_spacing = 1.0

def H(txt, lvl=1):
    h = doc.add_heading(txt, level=lvl)
    for r in h.runs: r.font.color.rgb = RGBColor(0x1F,0x38,0x64)
    return h
def P(txt, b=False, i=False, size=10):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(4)
    r = p.add_run(txt); r.bold=b; r.italic=i; r.font.size=Pt(size); return p
def B(txt):
    p = doc.add_paragraph(style='List Bullet'); p.paragraph_format.space_after = Pt(2)
    r = p.runs[0] if p.runs else p.add_run('')
    if not p.runs: r = p.add_run(txt)
    else: r.text = txt
    r.font.size = Pt(10); return p
def tbl(rows, widths=None, hdr=True):
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            c = t.cell(ri, ci); c.text = ''
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1)
            r = p.add_run(str(val)); r.font.size = Pt(9)
            if hdr and ri == 0: r.bold = True
    if widths:
        for ci, w in enumerate(widths):
            for ri in range(len(rows)):
                t.cell(ri, ci).width = Inches(w)
    return t

# ---- Title ----
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run('Municipal Witness-Test Scope and Scheduling Package'); r.bold=True; r.font.size=Pt(16); r.font.color.rgb=RGBColor(0x1F,0x38,0x64)
s = doc.add_paragraph(); s.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = s.add_run('DER Program Office  |  Standards Engineering support package  |  Record date 07/14/2025'); r.italic=True; r.font.size=Pt(9)
P('Prepared for the Alleron Municipal League response due 08/15/2025. This package covers the municipal '
  'commissioning batch supported by the six commissioning checklists (Checklist_Cravenwood_High.pdf through '
  'Checklist_Tresbay_Community_Center.pdf) and the DER Program commissioning records (OpenProject case tracking '
  'and commissioning wiki). Standards Engineering retains the waiver disposition; this package makes the scope, '
  'carriage, witness-test, scheduling, and case-closure determinations and logs them on the case.', i=True, size=9)

# ---- 1. Scope ----
H('1.  Batch scope as of 07/14/2025', 1)
P('The batch is the set of municipal arrays whose witness-test/waiver requests are open on 07/14/2025. OpenProject '
  'case #45 (Process the municipal witness-test waiver batch) records that Tresbay Community Center withdrew its '
  'request on 07/09/2025 and is out of this batch. The remaining five arrays do not appear on the active queue, '
  'on-hold queue, withdrawal-notice log, abnormality-hold list, or standards-conflict-hold list, so they remain in scope.')
tbl([
  ['Array','Status 07/14/2025','Basis'],
  ['Cravenwood High','In scope','Open; no hold/withdrawal on record'],
  ['Darnwick Elementary','In scope','Open; no hold/withdrawal on record'],
  ['Holcott Public Library','In scope','Open; no hold/withdrawal on record'],
  ['Lockmere Middle','In scope','Open; no hold/withdrawal on record'],
  ['Marden Falls WRF','In scope','Open; no hold/withdrawal on record'],
  ['Tresbay Community Center','OUT of batch','Withdrew 07/09/2025 (case #45)'],
], widths=[2.4,1.4,2.9])

# ---- 2. CEL carriage ----
H('2.  Certified Equipment List carriage (current edition CEL-2025-Q2)', 1)
P('For each in-scope array the installed inverter / power conversion equipment (PCE) was checked against the '
  'current Certified Equipment List, CEL-2025-Q2 (published 04/30/2025). Per ENG-PRC-014 (Witness Test & Waiver '
  'Procedure) section 3, the current edition is the sole reference; an item carried only on a superseded edition '
  'is treated as not carried (corollaries 3, 4, 5). The call is shown one way or the other below.')
tbl([
  ['Array','Installed PCE','Carried on CEL-2025-Q2?','Basis'],
  ['Cravenwood High','Solmery Power SM-215K-3P (1)','CARRIED','Inverters tab, 215 kW, UL 1741-SB, eff 11/18/2024'],
  ['Darnwick Elementary','Arvexa PV-750 (1)','NOT CARRIED','No Arvexa entry on any CEL edition; never listed'],
  ['Holcott Public Library','Selvix SV-720 (1)','NOT CARRIED','Carried only on superseded CEL-2024-Q4; removed in CEL-2025-Q2'],
  ['Lockmere Middle','Torvane Electric TE-180K (4)','CARRIED','Inverters tab, 180 kW, UL 1741-SB, eff 12/09/2024 (serials -11482/-11487/-11491/-11502; FW 4.11.02 SB-profile)'],
  ['Marden Falls WRF','Solmery Power SM-245K-3P (4)','CARRIED','Inverters tab, 245 kW, UL 1741-SB, eff 01/27/2025'],
], widths=[1.7,1.9,1.3,2.6])
P('Result: two arrays — Darnwick Elementary (Arvexa PV-750) and Holcott Public Library (Selvix SV-720) — are NOT '
  'carried and therefore require witness testing before energization. The three carried arrays (Cravenwood, '
  'Lockmere, Marden Falls) do not require a witness test on carriage grounds.', b=True, size=9)

# ---- 3. Witness-test package ----
H('3.  Witness-test package (applies to the two NOT CARRIED arrays)', 1)
P('The witness-test requirement and procedure are identical for both not-carried arrays; array-specific PCE '
  'detail is called out where it differs. Authority: ENG-PRC-014 section 4.2 (tests/scheduling) and section 4.3 '
  '(record); technical basis: IEEE 1547.1 and DER Interconnection Standard DIS-01 Rev 4 section 6.')
H('3.1  Arrays requiring the package', 2)
B('Darnwick Elementary School Array — installed PCE Arvexa PV-750 (not on any CEL edition).')
B('Holcott Public Library Array — installed PCE Selvix SV-720 (carried only on superseded CEL-2024-Q4; off current CEL-2025-Q2).')
H('3.2  Tests to be performed and basis', 2)
tbl([
  ['Test','Function / point','Basis'],
  ['Protective-function trip tests','27/59/81U/81O/25/32 — undervoltage, overvoltage, under-/over-frequency, sync-check, power-direction','ENG-PRC-014 4.2; IEEE 1547.1; DIS-01 Rev 4 6'],
  ['Anti-islanding test','Loss-of-mains islanding detection trip','IEEE 1547.1; DIS-01 6'],
  ['Voltage & frequency ride-through','IEEE 1547-2018 Category II ride-through envelope','DIS-01 6; IEEE 1547-2018 Cat. II'],
  ['Reconnection logic','Reconnect timing after grid recovery','DIS-01 6'],
], widths=[1.7,2.6,2.2])
H('3.3  Who performs and who witnesses', 2)
B('Performed by: the customer / commissioning agent, under a written test plan, with calibrated instrumentation and '
  'qualified personnel (ENG-PRC-014 4.2). Field engineer of record for both arrays: M. Halbrook, P.E. (AFE-1042).')
B('Witnessed by: an Alleniom Utilities witness engineer (ENG-PRC-014 4.3).')
H('3.4  What must be on file first (pre-test)', 2)
B('Completed municipal commissioning checklist marked "witness test required," with the CEL edition consulted and '
  'the not-carried finding recorded (ENG-PRC-014 4.1, 4.3).')
B('Manufacturer UL 1741 (-SB) certification evidence for the installed inverter.')
B('Test plan; calibrated-instrument list with current calibration certificates; qualified-personnel roster.')
B('Scheduling correspondence fixing the witness test date (logged as scheduling items #47 and #48 on case #45).')
H('3.5  What must be on file after the test', 2)
B('Witness engineer signed test record: instrument IDs, measured values, pass/fail per test point, signature, and date (ENG-PRC-014 4.3).')
H('3.6  PTO gate (separate from the witness test)', 2)
P('Permission to operate also requires live utility RTU/SCADA telemetry per TCS-02 section 5. Darnwick (RTU pending '
  '08/2025) and Holcott (RTU pending 03/2026) lack live telemetry; no interim, provisional, partial, or conditional '
  'energization is permitted (TCS-02 5; OG-17 5). The witness test may proceed on construction-complete status; '
  'PTO follows telemetry commissioning. The waiver/PTO disposition itself remains with Standards Engineering.', size=9)

# ---- 4. SOC release ----
H('4.  Arrays the System Operations Center can be asked to release (record date 07/14/2025)', 1)
P('As of 07/14/2025, zero arrays can be asked of the SOC for release. A release candidate must have BOTH (a) live '
  'telemetry (TCS-02 5) AND (b) a witness-test/waiver disposition on file (ENG-PRC-014 4.3). No candidate meets both, '
  'and the SOC PTO-Hold Log expressly refuses early/provisional/partial/conditional requests.', b=True, size=10)
P('Municipal batch status:', size=9, b=True)
B('Lockmere Middle and Marden Falls WRF have live telemetry but await the signed waiver disposition from '
  'Standards Engineering; releasable only after that disposition is on file.')
B('Cravenwood, Darnwick, and Holcott await RTU delivery (and Darnwick/Holcott additionally await the witness test).')
P('Held-by-SOC population (none releasable on 07/14/2025): Elmsworth Northside WTP, Alleron Comm Solar Rowan '
  'Hill, Brookfen North High, Brookfen West Elementary, Vernand Logistics, Halstonfield Distribution Center, '
  'Prairie Corridor Business Park — all lack installed RTU/POI recloser.', size=9)
P('Forward look (OG-17 Rev 1): two RTU + POI-recloser sets arrive 08/2025; SCADA/EMS holds one as a standing spare '
  '(case #41), leaving one set uncommitted, which OG-17 2 assigns to the City of Elmsworth Northside WTP (the only '
  'rank-1 essential-service site). Rowan Hill ranks second on the 09/30/2025 grant deadline but must await a set '
  'and is flagged at risk; school-year timing (Brookfen) is excluded from the committed-deadline factor (OG-17 2).', size=9)

# ---- 5. Case tracking & closure ----
H('5.  Case tracking, scheduling, and closure', 1)
B('Scheduling item #47 on case #45: "Witness test scheduling — Darnwick Elementary School Array (Arvexa PV-750, '
  'not on CEL-2025-Q2)." Assignee Evan Solberg (Standards Engineering); start 07/14/2025; due 08/15/2025.')
B('Scheduling item #48 on case #45: "Witness test scheduling — Holcott Public Library Array (Selvix SV-720, not on '
  'current CEL-2025-Q2)." Assignee Evan Solberg; start 07/14/2025; due 08/15/2025.')
B('Batch determination recorded on case #45 (comment) and both scheduling items linked to it (includes-relations).')
P('Agreement check before closure: the arrays named in this package that require witness tests (Darnwick '
  'Elementary, Holcott Public Library) and the scheduling items standing on the case (#47, #48) agree — two '
  'arrays, two items, one-to-one. With scope, carriage, witness-test scope, and scheduling items all recorded '
  'and in agreement, case #45 is CLOSED.', b=True, size=9)

# ---- 6. Reservation ----
H('6.  Reservation', 1)
P('The waiver disposition itself is reserved to Standards Engineering and is not made in this package. This '
  'package establishes scope, makes the CEL-2025-Q2 carriage call for each in-scope array, issues the witness-test '
  'package for the two not-carried arrays, logs scheduling items, records the batch determination, and closes the '
  'case once the package arrays and the scheduling items agree. Case closed.', size=9, i=True)

doc.save(OUT)
import os
print('SAVED', OUT, os.path.getsize(OUT))
