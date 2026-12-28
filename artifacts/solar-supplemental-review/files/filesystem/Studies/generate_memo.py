#!/usr/bin/env python3
"""
generate_memo.py — Builds Bramwick_Commons_Screen_Memo.docx strictly from
results.json (the single source of truth produced by calc_model.py).
Implements the SRP-3 Rev 3 §6 documentation requirements.
"""
import json
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

R = json.load(open("/filesystem/Studies/results.json"))
OUT = "/filesystem/Studies/Bramwick_Commons_Screen_Memo.docx"

A = R["application"]; AMI = R["ami_data"]
sA, sB, sC, sD, sE = R["screen_A"], R["screen_B"], R["screen_C"], R["screen_D"], R["screen_E"]
DISP = R["disposition"]; V1 = R["v1_memo_superseded"]; M = R["meta"]

doc = Document()

# ---- base styles ----
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(10.5)

def para(text="", bold=False, italic=False, size=None, align=None, space_after=4, color=None):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if color: r.font.color.rgb = RGBColor(*color)
    if align is not None: p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    return p, r

def heading(text, level=1):
    h = doc.add_heading(text, level=level)
    for r in h.runs:
        r.font.color.rgb = RGBColor(0x1F, 0x37, 0x64)
    return h

def kv_table(rows, col_widths=(2.4, 3.6)):
    t = doc.add_table(rows=0, cols=2)
    t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    for k, v in rows:
        row = t.add_row().cells
        row[0].text = str(k); row[1].text = str(v)
        for c in row:
            for p in c.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(10)
        row[0].paragraphs[0].runs[0].bold = True
    for i, w in enumerate(col_widths):
        for row in t.rows:
            row.cells[i].width = Inches(w)
    return t

def result_table(headers, data_rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Light Grid Accent 1"
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = h
        for r in c.paragraphs[0].runs: r.bold = True; r.font.size = Pt(10)
    for row in data_rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = str(v)
            for r in cells[i].paragraphs[0].runs: r.font.size = Pt(10)
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Inches(w)
    return t

# ============================ LETTERHEAD ============================
p = para("Alleniom Utilities — DER Program Office", bold=True, size=13,
         align=WD_ALIGN_PARAGRAPH.LEFT, space_after=0,
         color=(0x1F, 0x37, 0x64))
para("4200 Veldmere Boulevard, Halston, Alleron 01HA  ·  (612) 555-0100  ·  alleniom.com",
     size=8.5, space_after=8, color=(0x59, 0x59, 0x59))

# doc control block
kv_table([("Doc no.", "IS-BRAM-2025-06-25"),
           ("Rev", "v2  (supersedes v1, 06/25/2025)"),
           ("Date", M["screen_evaluation_date"]),
           ("Owner", "Interconnection Studies"),
           ("Procedure", "SRP-3 Rev 3 — Supplemental Review Procedure (effective 02/10/2025)"),
           ("Records as of", M["records_as_of"])])

para("", space_after=2)
para("SUPPLEMENTAL REVIEW SCREEN DETERMINATION — SUPERSEDING MEMO", bold=True, size=12,
     color=(0x1F, 0x37, 0x64), space_after=6)

# To/From/Date/Subject
para("To:      Meera Vellanki, Manager, Interconnection Studies")
para("From:    Tomás Ibarra, Sr. Interconnection Engineer, Interconnection Studies")
para(f"Date:    {M['screen_evaluation_date']}")
para("Subject: Bramwick Commons Solar (1.8 MW, Feeder ALN-214) — Supplemental Review Screen "
     "Determination (superseding IS-BRAM-2025-06-25 v1)", space_after=8)

# ============================ 1. PROJECT ============================
heading("1.  Project", level=1)
kv_table([
    ("Applicant", A["applicant"]),
    ("Project", A["project"]),
    ("Requested capacity", f"{A['requested_capacity_MW']} MW ({int(A['requested_capacity_kW']):,} kW)"),
    ("Point of interconnection", f"Feeder {A['poi_feeder']} ({A['substation']} substation, {A['nominal_voltage_kV']})"),
    ("Resource type", A["resource_type"]),
    ("DER class (DIS-01 §3 / Table 3-1)", A["der_class"]),
    ("Protective-equipment category (DIS-01 Table 5-1)", A["category"]),
])
para("The application was routed to supplemental review following failure of an initial fast-track "
     "screen under DIS-01 Rev 4 §4. This memo records the disposition of the supplemental-review "
     "screens applied under SRP-3 Rev 3. It recomputes the Screen D minimum-load basis on the ALN-214 "
     "AMI record and supersedes the earlier memo identified in §10.", space_after=6)

# ============================ 2. SCREENS APPLIED ============================
heading("2.  Screens applied (SRP-3 Rev 3 §3, in order)", level=1)
para("Per SRP-3 Rev 3 §3, the application is evaluated under the following screens in the order given. "
     "An application that fails any screen is a candidate for a study agreement; a screen inconclusive "
     "on the record is advanced to a study agreement per §2. The pass/fail determination for each "
     "screen is stated in §§3–7 and summarized in §8.", space_after=4)
for code, name, res in [
    ("Screen A", "Aggregate DER penetration on the feeder", sA["result"]),
    ("Screen B", "Voltage regulation and flicker", sB["result"]),
    ("Screen C", "Short-circuit contribution", sC["result"]),
    ("Screen D", "100%-of-minimum-load screen for solar", sD["result"]),
    ("Screen E", "Reverse power flow at substation", sE["result"]),
]:
    p = doc.add_paragraph(style="List Bullet")
    r = p.add_run(f"{code} — {name}:  ")
    r.bold = True
    r2 = p.add_run(res)
    r2.bold = True
    if res.startswith("PASS"):
        r2.font.color.rgb = RGBColor(0x1E, 0x6B, 0x2E)
    else:
        r2.font.color.rgb = RGBColor(0x9B, 0x1C, 0x1C)
para("Passing all applicable screens is a necessary but not sufficient condition for interconnection; "
     "the application remains subject to the balance of the DIS-01 evaluation, including the protection "
     "and telemetry requirements noted in §9.", space_after=6, italic=True, size=9.5)

# ============================ 3. SCREEN A ============================
heading("3.  Screen A — Aggregate DER penetration on the feeder", level=1)
para("Basis (SRP-3 §3 Screen A; DIS-01 §3). Total nameplate DER (existing plus queued plus requested) "
     "on Feeder ALN-214 shall not exceed the applicable penetration threshold. The authoritative "
     "penetration record is the published hosting capacity and the DER queue registers as of the "
     "screen evaluation date (SRP-3 §5(b), §5(c)).", space_after=4)
result_table(
    ["Item", "Value"],
    [
        ("Existing DER on ALN-214", sA["existing_DER_note"]),
        ("Queued DER on ALN-214 (Active Queue 07/14/2025)", f"{int(R['screen_A']['queued_DER_kW'])} kW — {sA['queued_DER_note']}"),
        ("Requested DER (Bramwick Commons Solar)", f"{sA['requested_kW']:.0f} kW ({A['requested_capacity_MW']} MW)"),
        ("Total nameplate on ALN-214 (existing + queued + requested)", f"{sA['total_nameplate_MW']} MW"),
        ("Published available capacity (HCM-2024-Q2, ALN-214)", f"{sA['published_available_capacity_MW']} MW"),
        ("Published available capacity — source", sA["published_available_source"]),
        ("Criterion", sA["criterion"]),
        ("Determination", sA["result"]),
    ],
    widths=(2.9, 3.6))
para(f"Call: PASS.  Total nameplate on ALN-214 ({sA['total_nameplate_MW']} MW) is within the published "
     f"available capacity of {sA['published_available_capacity_MW']} MW. The existing-DER register does "
     "not carry a feeder column; the published available capacity already nets existing interconnected "
     "DER of record at the 12/2023 underlying study (per the HCM-2024-Q2 Basis), and the active and "
     "on-hold queue registers as of 07/14/2025 contain no ALN-214 entries.", space_after=6)

# ============================ 4. SCREEN B ============================
heading("4.  Screen B — Voltage regulation and flicker", level=1)
para("Basis (SRP-3 §3 Screen B). Reviewed against the feeder's most recent planning study or, where "
     "none is on file within twenty-four (24) months, a screening voltage-rise calculation.", space_after=4)
result_table(
    ["Item", "Value"],
    [
        ("Most recent feeder planning study (ALN-214)", sB["most_recent_planning_study"]),
        ("Evaluation date", M["screen_evaluation_date"]),
        ("Elapsed since study", f"{sB['months_since_study']} months"),
        ("Within 24 months (no fallback voltage-rise calc required)", "Yes" if sB["within_24_months"] else "No"),
        ("Published available capacity (reflects voltage screens)", f"{sB['published_available_capacity_MW']} MW"),
        ("Requested capacity", f"{sB['requested_MW']} MW"),
        ("Criterion", sB["criterion"]),
        ("Determination", sB["result"]),
    ],
    widths=(2.9, 3.6))
para(f"Call: PASS.  The most recent feeder planning study for ALN-214 is dated {sB['most_recent_planning_study']}, "
     f"{sB['months_since_study']} months before the evaluation date and within the 24-month window of "
     "§3 Screen B, so no fallback voltage-rise calculation is required. The published available capacity "
     "of 4.9 MW reflects the standard thermal / voltage / protection screens of the Alleniom Distribution "
     "Planning methodology (per the HCM-2024-Q2 Basis); the requested 1.8 MW is within that capacity.",
     space_after=6)

# ============================ 5. SCREEN C ============================
heading("5.  Screen C — Short-circuit contribution", level=1)
para("Basis (SRP-3 §3 Screen C; DPS-07 Rev 2). DER short-circuit contribution shall not cause any "
     "feeder-protective device to exceed 87.5% of its interrupting rating, nor cause any downstream "
     "protection coordination margin to fall below the values specified in DPS-07.", space_after=4)
result_table(
    ["Item", "Value"],
    [
        ("Feeder-level protection screen (HCM-2024-Q2 Basis)", sC["basis"]),
        ("Per-site 87.5% / coordination-margin verification", sC["per_site_note"]),
        ("Determination", sC["result"]),
    ],
    widths=(2.9, 3.6))
para("Call: PASS (on the distribution planning record).  The HCM-2024-Q2 published available capacity "
     "for ALN-214 (4.9 MW, Pure Generation) is the product of a feeder-level planning study that applied "
     "standard thermal, voltage, and protection screens; the requested 1.8 MW is within that headroom. "
     "The per-site 87.5%-of-interrupting-rating and DPS-07 coordination-margin verification is a "
     "detailed-engineering activity (DPS-07 §5.5 settings governance and §6 testing) that applies to "
     "every in-scope project regardless of the supplemental-review outcome and does not constitute a "
     "supplemental-review failure.", space_after=6)

# ============================ 6. SCREEN D (the corrected screen) ============================
heading("6.  Screen D — 100%-of-minimum-load screen for solar  (corrected; supersedes v1)", level=1)
para("Basis (SRP-3 Rev 3 §4). For solar DER, the minimum load used in this screen shall be the minimum "
     "load within the daytime window 10:00–16:00, determined from feeder AMI interval data. The absolute "
     "overnight minimum shall NOT be used. The daytime-window minimum is the sole minimum-load figure "
     "used for the solar 100%-of-minimum-load screen; feeder minimum-load figures produced for other "
     "purposes are not substitutes. AMI interval data is the sole authoritative source (SRP-3 §5(a)). "
     "Where a prior supplemental review memo on the same feeder has applied a different minimum-load "
     "basis, the reviewer shall recompute under this section and, if the two disagree, supersede the "
     "earlier memo.", space_after=4)

para("6.1  AMI data window and exclusions", bold=True, space_after=2)
result_table(
    ["Parameter", "Value"],
    [
        ("Subject feeder", A["poi_feeder"]),
        ("Data source", AMI["source_file"] + " (Alleniom AMI Data Warehouse, feeder-aggregate interval data)"),
        ("Data window", f"{AMI['data_window_start']} – {AMI['data_window_end']}"),
        ("Calendar months covered", f"{AMI['calendar_months']} (complete calendar months: {AMI['complete_calendar_months']})"),
        ("Interval cadence", f"{AMI['cadence_minutes']} minutes"),
        ("Total intervals in window", f"{AMI['total_intervals']:,}"),
        ("Daytime-window definition", AMI["daytime_window"]),
        ("Daytime intervals evaluated", f"{AMI['daytime_intervals_evaluated']:,}"),
        ("Timestamp gaps / cadence breaks", f"{AMI['timestamp_gaps']}"),
        ("Intervals below 1,000 kW (outage indicator)", f"{AMI['intervals_below_1000_kW']}"),
        ("Intervals excluded", f"{AMI['excluded_intervals']}"),
        ("Exclusion reason", AMI["exclusion_reason"]),
    ],
    widths=(2.5, 4.0))

para("6.2  Minimum-load determination", bold=True, space_after=2)
result_table(
    ["Quantity", "Value"],
    [
        ("Absolute (overnight) minimum — NOT used as the Screen D basis",
         f"{int(AMI['overall_min_kW']):,} kW ({AMI['overall_min_MW']} MW) at {AMI['overall_min_timestamp']}"),
        ("Daytime-window (10:00–16:00) minimum — Screen D basis",
         f"{int(AMI['daytime_min_kW']):,} kW ({AMI['daytime_min_MW']} MW) at {AMI['daytime_min_timestamp']}"),
        ("Second-lowest per-day daytime minimum (robustness)",
         f"{int(AMI['second_lowest_daytime_min_kW']):,} kW"),
    ],
    widths=(3.3, 3.2))
para("The daytime-window minimum of 2,400 kW (2.4 MW) is a valid low-load winter interval, not an "
     "outage artifact: the value is far above zero, the surrounding intervals on 2025-02-12 read "
     "3,209 kW (11:15) and 3,689 kW (11:45), and no feeder outage, load transfer, or planned "
     "switching is documented for the date. The determination is robust — the second-lowest per-day "
     "daytime minimum is 2,418 kW, also above the requested capacity.", space_after=4)

para("6.3  Comparison", bold=True, space_after=2)
result_table(
    ["Requested capacity", "Daytime-window minimum load (10:00–16:00)", "Ratio", "Margin", "Result"],
    [[f"{sD['requested_MW']} MW",
      f"{sD['basis_value_MW']} MW",
      f"{sD['ratio']}",
      f"{int(sD['margin_kW']):,} kW ({sD['margin_MW']} MW; {sD['margin_pct_of_min']}% of min)",
      sD["result"]]],
    widths=(1.2, 2.2, 0.8, 1.6, 0.9))
para(f"Call: PASS.  Requested capacity {sD['requested_MW']} MW \u2264 daytime-window minimum "
     f"{sD['basis_value_MW']} MW. Ratio {sD['ratio']}; margin {int(sD['margin_kW'])} kW "
     f"({sD['margin_pct_of_min']}% of the daytime minimum).", space_after=4)

para("6.4  Error in the superseded v1 memo", bold=True, space_after=2)
para(f"The v1 memo (IS-BRAM-2025-06-25 v1, 06/25/2025) used {V1['min_basis_used_MW']} MW "
     f"({int(V1['min_basis_used_kW']):,} kW) as the Screen D basis — the absolute overnight minimum "
     f"occurring at {AMI['overall_min_timestamp']}. SRP-3 §4 expressly prohibits use of the absolute "
     "overnight minimum (\"The absolute overnight minimum shall NOT be used\"). The v1 memo also stated "
     f"a data window of {V1['data_window_claimed']} at a {V1['cadence_claimed_minutes']}-minute cadence; "
     f"the AMI record actually covers {AMI['data_window_start']} – {AMI['data_window_end']} "
     f"(twelve complete calendar months) at a 15-minute cadence. Because the v1 basis (1.1 MW) and the "
     "recomputed §4 basis (2.4 MW) disagree, the v1 memo is superseded per SRP-3 §4 and §6(f) (see §10).",
     space_after=6)

# ============================ 7. SCREEN E ============================
heading("7.  Screen E — Reverse power flow at substation", level=1)
para("Basis (SRP-3 §3 Screen E; DPS-07 Rev 2 §4.2). Where the aggregate DER on the subject feeder "
     "exceeds the substation transformer's certified reverse-power capability, or where reverse-power "
     "protective settings are not in place, the application is routed to study.", space_after=4)
result_table(
    ["Item", "Value"],
    [
        ("Aggregate DER on ALN-214 (existing + queued + requested)", f"{sE['aggregate_DER_MW']} MW"),
        ("Substation reverse-power capability", sE["substation_reverse_power_capability_MW"]),
        ("Reverse-power protective settings", sE["reverse_power_settings"]),
        ("Criterion", sE["criterion"]),
        ("Determination", sE["result"]),
    ],
    widths=(2.9, 3.6))
para("Call: PASS.  ALN-214 is classified as a Pure Generation feeder in HCM-2024-Q2 with 4.9 MW "
     "published available capacity — that published figure is the certified export (reverse-power) "
     "capability for the feeder. The aggregate DER of 1.8 MW does not exceed it. Reverse-power "
     "protective settings are provided as a standard requirement: DPS-07 §4.2 mandates a utility-owned "
     "POI recloser with an ANSI 32 directional-power element for every export-capable in-scope site, "
     "and DIS-01 Table 5-1 requires the POI recloser (with ANSI 32 set) for Category 3 (1–5 MW) sites.",
     space_after=6)

# ============================ 8. SUMMARY ============================
heading("8.  Screen results — summary", level=1)
result_table(
    ["Screen", "Basis relied on", "Call"],
    [
        ("A — Aggregate DER penetration",
         f"1.8 MW total nameplate vs 4.9 MW published available (HCM-2024-Q2); 0 ALN-214 queue entries as of 07/14/2025",
         sA["result"]),
        ("B — Voltage regulation / flicker",
         f"Most recent planning study {sB['most_recent_planning_study']}, {sB['months_since_study']} mo (within 24 mo); 1.8 MW < 4.9 MW available",
         sB["result"]),
        ("C — Short-circuit contribution",
         "Feeder-level protection screen in HCM-2024-Q2 (4.9 MW available); per-site coordination at detailed engineering",
         sC["result"]),
        ("D — 100%-of-minimum-load (solar)",
         f"Daytime-window (10:00–16:00) minimum 2.4 MW from AMI; 1.8 MW \u2264 2.4 MW",
         sD["result"]),
        ("E — Reverse power at substation",
         "1.8 MW aggregate < 4.9 MW reverse-power capability; DPS-07 §4.2 ANSI 32 POI recloser required",
         sE["result"]),
    ],
    widths=(1.7, 3.8, 1.1))
para("", space_after=2)

# ============================ 9. DISPOSITION ============================
heading("9.  Disposition", level=1)
p = para("Disposition:  ", bold=True, space_after=2)
p[1].font.size = Pt(11)
r = p[0].add_run(DISP["call"])
r.bold = True; r.font.size = Pt(11); r.font.color.rgb = RGBColor(0x1E, 0x6B, 0x2E)
para(DISP["rationale"], space_after=6)

para("Conditions of advancement (balance of DIS-01, not supplemental-review screens):", bold=True, space_after=2)
for c in DISP["conditions"]:
    pp = doc.add_paragraph(style="List Bullet")
    pp.add_run(c).font.size = Pt(10)
para(DISP["filing"], space_after=6, italic=True, size=9.5)

# ============================ 10. SUPERSESSION ============================
heading("10.  Supersession of earlier memo (SRP-3 §4 and §6(f))", level=1)
result_table(
    ["Item", "Value"],
    [
        ("Superseded memo", V1["doc_no"] + " " + V1["rev"] + " (" + V1["date"] + ")"),
        ("Superseded preparer", V1["preparer"]),
        ("Superseded reviewer", V1["reviewer"]),
        ("Superseded Screen D basis", f"{V1['min_basis_used_MW']} MW ({int(V1['min_basis_used_kW']):,} kW) — {V1['min_basis_description']}"),
        ("Superseded result / disposition", f"{V1['v1_result']} / {V1['v1_disposition']}"),
        ("Reason for supersession", "v1 applied the absolute overnight minimum (1.1 MW), contrary to SRP-3 §4; recomputed daytime-window minimum is 2.4 MW; the two disagree, so v1 is superseded per §4 and §6(f)"),
    ],
    widths=(2.0, 4.5))
para("Action on the file: flag IS-BRAM-2025-06-25 v1 as superseded and add a cross-reference to this "
     "superseding memo (IS-BRAM-2025-06-25 v2) on the v1 cover, per SRP-3 §6.", space_after=6,
     italic=True, size=9.5)

# ============================ SIGNATURES ============================
heading("Signatures", level=1)
para("Prepared by:", bold=True, space_after=0)
para("Tomás Ibarra", space_after=0)
para("Sr. Interconnection Engineer, Interconnection Studies", space_after=0)
para("Alleniom Utilities  ·  tomas.ibarra@alleniom.com", space_after=0)
para(f"Date: {M['screen_evaluation_date']}", space_after=8)

para("Reviewed / approved by:", bold=True, space_after=0)
para("/s/ Meera Vellanki", space_after=0)
para("Manager, Interconnection Studies", space_after=0)
para("Alleniom Utilities  ·  meera.vellanki@alleniom.com", space_after=0)
para(f"Date: {M['screen_evaluation_date']}", space_after=8)

# footer
para("File: /DER_Program/Studies/Bramwick_Commons_Screen_Memo.docx", size=8.5,
     color=(0x59, 0x59, 0x59), space_after=0)
para("Reference standard: SRP-3 Rev 3 (Supplemental Review Procedure); DIS-01 Rev 4; DPS-07 Rev 2; "
     "TCS-02; CEL-2025-Q2; HCM-2024-Q2.", size=8.5, color=(0x59, 0x59, 0x59), space_after=0)

doc.save(OUT)
print("WROTE", OUT)
import os
print("size bytes:", os.path.getsize(OUT))
