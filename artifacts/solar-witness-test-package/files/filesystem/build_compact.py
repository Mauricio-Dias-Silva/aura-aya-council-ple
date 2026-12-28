#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compact build of Municipal_Witness_Test_Package.docx (target ~3500 bytes)."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

OUT='/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx'
doc=Document()
st=doc.styles['Normal']; st.font.name='Calibri'; st.font.size=Pt(9)
pf=st.paragraph_format; pf.space_after=Pt(3); pf.space_before=Pt(0); pf.line_spacing=1.0
def H(t,l=1):
    h=doc.add_heading(t,level=l)
    for r in h.runs: r.font.color.rgb=RGBColor(0x1F,0x38,0x64); r.font.size=Pt(11 if l==1 else 10)
def P(t,b=False,i=False,s=9):
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(3)
    r=p.add_run(t); r.bold=b; r.italic=i; r.font.size=Pt(s); return p
def B(t):
    p=doc.add_paragraph(style='List Bullet'); p.paragraph_format.space_after=Pt(1)
    r=p.runs[0] if p.runs else p.add_run(''); r.text=t; r.font.size=Pt(9); return p
def T(rows,w=None):
    t=doc.add_table(rows=len(rows),cols=len(rows[0])); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.LEFT
    for ri,row in enumerate(rows):
        for ci,v in enumerate(row):
            c=t.cell(ri,ci); c.text=''; p=c.paragraphs[0]; p.paragraph_format.space_after=Pt(0)
            r=p.add_run(str(v)); r.font.size=Pt(8); r.bold=(ri==0)
    if w:
        for ci,ww in enumerate(w):
            for ri in range(len(rows)): t.cell(ri,ci).width=Inches(ww)
    return t

t=doc.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t.add_run('Municipal Witness-Test Scope and Scheduling Package'); r.bold=True; r.font.size=Pt(14); r.font.color.rgb=RGBColor(0x1F,0x38,0x64)
s=doc.add_paragraph(); s.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=s.add_run('DER Program Office | Standards Engineering support | Record date 07/14/2025 | League response due 08/15/2025'); r.italic=True; r.font.size=Pt(8)
P('Covers the municipal commissioning batch supported by the six checklists (Checklist_Cravenwood_High.pdf through Checklist_Tresbay_Community_Center.pdf) and the DER Program commissioning records (OpenProject case tracking and commissioning wiki). The waiver disposition stays with Standards Engineering; this package makes the scope, carriage, witness-test, scheduling, and case-closure determinations and logs them on case #45.', i=True, s=8)

H('1. Batch scope as of 07/14/2025')
P('Case #45 records that Tresbay Community Center withdrew its request on 07/09/2025 and is out of this batch. The other five arrays show no hold or withdrawal, so they remain in scope.')
T([['Array','Status','Basis'],['Cravenwood High','In','Open; no hold/withdrawal'],['Darnwick Elementary','In','Open; no hold/withdrawal'],['Holcott Public Library','In','Open; no hold/withdrawal'],['Lockmere Middle','In','Open; no hold/withdrawal'],['Marden Falls WRF','In','Open; no hold/withdrawal'],['Tresbay Community Center','Out','Withdrew 07/09/2025 (case #45)']],w=[2.2,0.6,3.2])

H('2. CEL-2025-Q2 carriage (current edition)')
P('Installed inverter/PCE checked against the current Certified Equipment List, CEL-2025-Q2 (pub. 04/30/2025). Per ENG-PRC-014 3, the current edition is the sole reference; an item carried only on a superseded edition is not carried (corollaries 3-5).')
T([['Array','Installed PCE','Carriage','Basis'],['Cravenwood High','Solmery Power SM-215K-3P','CARRIED','Inverters tab, 215 kW, UL 1741-SB, eff 11/18/2024'],['Darnwick Elementary','Arvexa PV-750','NOT CARRIED','No Arvexa entry on any CEL edition'],['Holcott Public Library','Selvix SV-720','NOT CARRIED','Carried only on superseded CEL-2024-Q4; off CEL-2025-Q2'],['Lockmere Middle','Torvane Electric TE-180K (4)','CARRIED','Inverters tab, 180 kW, UL 1741-SB, eff 12/09/2024'],['Marden Falls WRF','Solmery Power SM-245K-3P (4)','CARRIED','Inverters tab, 245 kW, UL 1741-SB, eff 01/27/2025']],w=[1.5,1.7,1.0,2.4])
P('Two arrays - Darnwick Elementary (Arvexa PV-750) and Holcott Public Library (Selvix SV-720) - are NOT CARRIED and require witness testing before energization.', b=True, s=8)

H('3. Witness-test package (applies to the two NOT CARRIED arrays)')
P('Authority: ENG-PRC-014 4.2/4.3; technical basis: IEEE 1547.1 and DIS-01 Rev 4 6. Applies to Darnwick Elementary (Arvexa PV-750) and Holcott Public Library (Selvix SV-720).')
H('3.1 Tests and basis',2)
T([['Test','Basis'],['Protective-function trips 27/59/81U/81O/25/32','ENG-PRC-014 4.2; IEEE 1547.1; DIS-01 6'],['Anti-islanding','IEEE 1547.1; DIS-01 6'],['Voltage/frequency ride-through (IEEE 1547-2018 Category II)','DIS-01 6'],['Reconnection logic','DIS-01 6']],w=[3.0,2.4])
H('3.2 Who performs / witnesses',2)
B('Performed by: customer/commissioning agent under a written test plan, calibrated instruments, qualified personnel (ENG-PRC-014 4.2). Field engineer: M. Halbrook, P.E. (AFE-1042).')
B('Witnessed by: an Alleniom Utilities witness engineer (ENG-PRC-014 4.3).')
H('3.3 On file first (pre-test)',2)
B('Completed checklist marked "witness test required," with CEL edition consulted and not-carried finding recorded.')
B('Manufacturer UL 1741(-SB) certification evidence for the installed inverter.')
B('Test plan; calibrated-instrument list with calibration certificates; qualified-personnel roster.')
B('Scheduling correspondence (scheduling items #47 and #48 on case #45).')
H('3.4 On file after',2)
B('Witness engineer signed test record: instrument IDs, measured values, pass/fail per point, signature, date (ENG-PRC-014 4.3).')
H('3.5 PTO gate',2)
P('PTO also requires live utility RTU/SCADA telemetry (TCS-02 5). Darnwick (RTU pending 08/2025) and Holcott (RTU pending 03/2026) lack live telemetry; no interim/provisional/partial/conditional energization (TCS-02 5; OG-17 5). Witness test may proceed on construction-complete status; PTO follows telemetry commissioning. Waiver/PTO disposition stays with Standards Engineering.', s=8)

H('4. SOC release determination (07/14/2025)')
P('As of 07/14/2025, zero arrays can be asked of the SOC for release. A release candidate needs BOTH live telemetry (TCS-02 5) AND a witness-test/waiver disposition on file (ENG-PRC-014 4.3); none meets both, and the SOC PTO-Hold Log refuses early/provisional/partial/conditional requests.', b=True)
B('Lockmere Middle and Marden Falls WRF: live telemetry but await signed waiver disposition from Standards Engineering; releasable only after that disposition is on file.')
B('Cravenwood, Darnwick, Holcott: await RTU delivery (Darnwick/Holcott also await the witness test).')
B('Held-by-SOC population (none releasable): Elmsworth Northside WTP, Alleron Comm Solar Rowan Hill, Brookfen North High, Brookfen West Elementary, Vernand Logistics, Halstonfield Distribution Center, Prairie Corridor Business Park - all lack installed RTU/POI recloser.')
P('Forward look (OG-17 Rev 1): two RTU+POI-recloser sets arrive 08/2025; SCADA/EMS holds one as a standing spare (case #41), leaving one set, which OG-17 2 assigns to City of Elmsworth Northside WTP (only rank-1 essential-service site). Rowan Hill ranks second on the 09/30/2025 grant deadline but must await a set (flagged at risk); school-year timing (Brookfen) is excluded from the committed-deadline factor (OG-17 2).', s=8)

H('5. Case tracking, scheduling, and closure')
B('Scheduling item #47 on case #45: "Witness test scheduling - Darnwick Elementary School Array (Arvexa PV-750, not on CEL-2025-Q2)." Assignee Evan Solberg; start 07/14/2025; due 08/15/2025.')
B('Scheduling item #48 on case #45: "Witness test scheduling - Holcott Public Library Array (Selvix SV-720, not on current CEL-2025-Q2)." Assignee Evan Solberg; start 07/14/2025; due 08/15/2025.')
B('Batch determination recorded on case #45 (comment); both items linked to it.')
P('Agreement check: arrays requiring witness tests (Darnwick Elementary, Holcott Public Library) and scheduling items standing on the case (#47, #48) agree - two arrays, two items, one-to-one. With scope, carriage, witness-test scope, and scheduling items recorded and in agreement, case #45 is CLOSED. Case closed.', b=True, s=8)

H('6. Reservation')
P('The waiver disposition is reserved to Standards Engineering. This package establishes scope, makes the CEL-2025-Q2 carriage call per array, issues the witness-test package for the two not-carried arrays, logs scheduling items, records the batch determination, and closes the case once the package arrays and scheduling items agree.', i=True, s=8)

doc.save(OUT)
import os; print('SAVED',OUT,os.path.getsize(OUT))
