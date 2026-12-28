#!/usr/bin/env python3
"""generate_memo.py — builds Memo_to_Callaway_Spillway_2026-10-31.docx from results.json."""
import json
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

R = json.load(open("/filesystem/results.json"))

doc = Document()

# ---- base styles ----
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(10.5)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.08

def H(text, size=12, color=(0x1F,0x37,0x64), space_before=10, space_after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True; r.font.size = Pt(size); r.font.color.rgb = RGBColor(*color)
    return p

def P(text, bold=False, italic=False, size=10.5, space_after=6, align=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    if align: p.alignment = align
    r = p.add_run(text)
    r.bold = bold; r.italic = italic; r.font.size = Pt(size)
    return p

def BUL(text, level=0):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Inches(0.30 + 0.25*level)
    p.paragraph_format.space_after = Pt(3)
    p.add_run(text)
    return p

# ============================ LETTERHEAD / TITLE ============================
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("SUNDIAL ENGINEERING & SURVEY"); r.bold=True; r.font.size=Pt(13)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("4720 South Rainbow Boulevard, Suite 210  ·  Las Vegas, Nevada 89103  ·  (702) 555-0142  ·  NV COA No. C-3874")
r.font.size=Pt(8.5); r.font.color.rgb=RGBColor(0x55,0x55,0x55)
# rule
p = doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("_"*92); r.font.color.rgb=RGBColor(0x1F,0x37,0x64); r.font.size=Pt(8)

p = doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("MEMORANDUM"); r.bold=True; r.font.size=Pt(15)

# ---- header table ----
rec = R["project"]
hdr = [
    ("TO:",   "Mr. Garrett Nokes, VP Land Development — Callaway Land Partners"),
    ("FROM:", "Max Braddock, Project Manager — Sundial Engineering & Survey (Project 2201-03)"),
    ("DATE:", rec["memo_date"]),
    ("RE:",   "Emergency Spillway, Sheet C-9 — Response to County Comment G-4; Engineering Disposition and Path Forward"),
    ("PROJECT:", "Desert Sage Ranch — Phase 3 Improvement Plans (IP-26-100288) — Desert Sage Ranch, 140 acres, Phases 1, 2 & 3"),
]
t = doc.add_table(rows=0, cols=2); t.alignment=WD_TABLE_ALIGNMENT.LEFT
t.allow_autofit = True
for k,v in hdr:
    row = t.add_row().cells
    rk = row[0].paragraphs[0].add_run(k); rk.bold=True; rk.font.size=Pt(10)
    rk.font.color.rgb=RGBColor(0x1F,0x37,0x64)
    rv2 = row[1].paragraphs[0].add_run(v); rv2.font.size=Pt(10)
row[0].width=Inches(1.0); row[1].width=Inches(5.5)
P("")

# ============================ 1. PURPOSE ============================
H("1.  Purpose")
P("County Public Works issued its first-round plan-check comments on the Phase 3 improvement plans on "
  "October 9, 2026 [P3C]. Comment G-4 states: \u201CThe emergency spillway shown on Sheet C-9 lacks freeboard "
  "dimensioning and downstream apron details. Provide sizing calculations, spillway section, and erosion "
  "protection consistent with the RFCD Hydrologic Criteria and Drainage Design Manual.\u201D Before I assign "
  "the drainage lead, this memo records Sundial\u2019s engineering disposition on four questions: (1) whether "
  "G-4 can be answered with what is on Sheet C-9 today; (2) whether the revisions required to close G-4 "
  "trigger a formal amendment to the accepted Master Drainage Study; (3) what the spillway detail and basin "
  "notes on C-9 currently say; and (4) where the emergency overflow ends up once it leaves the berm. A "
  "committed disposition is given for each question \u2014 no options are presented. Every value below carries "
  "its units and the record it is taken from; all quantities were computed at full precision in the project "
  "calculation model (calc_model.py) and written to results.json, with no intermediate rounding.")

# ============================ 2. RECORDS REVIEWED ============================
H("2.  Records Reviewed")
P("The dispositions below are worked against the following project records (short tags used inline):", italic=True)
rc = R["records_cited"]
for tag, cit in rc.items():
    BUL(f"[{tag}]  {cit}")
BUL("[QAQC]  Tab 3 (Cross-Reference Check), item 27 (weir crest detail) and item 29 (basin outlet swale section).")

# ============================ 3. DISPOSITIONS ============================
H("3.  Dispositions (Committed)")
d = R["dispositions"]

H("3.1  Does the emergency spillway as drawn hold up?", size=11, space_before=6)
holds = d["does_spillway_hold_up"]
P("Disposition: It holds up for the accepted 100-year design event, but it does NOT hold up under the "
  "engineer\u2019s own revised hydrology, and its intended (exceedance) function is unverified from the record.")
BUL("Design event, accepted study \u2014 YES. Under the accepted Master Drainage Study, the routed 100-year, "
    "24-hour water surface is 2,857.91 ft [MDS App. D-2; C-9; HGL], which is 0.59 ft below the spillway crest "
    "of 2,858.50 ft [C-9 detail 4/C-9; MDS App. D-2] and 1.29 ft below the top of berm of 2,859.20 ft "
    "[C-9; C-6; MDS App. D-2]. The spillway is therefore NOT engaged in the design event, and the 1.29 ft of "
    "freeboard meets the CCRFCD 1.0 ft minimum [P2C G-3; C-9 basin notes]. The storm-drain HGL is robust to "
    "the spillway engaging: with the tailwater raised to the spillway crest (2,858.50 ft), the HGL rises no "
    "more than 0.4 ft at S-14 and freeboard at every Line A structure stays above the 0.50 ft minimum [HGL "
    "sensitivity note].")
BUL("Exceedance (safety) function \u2014 UNVERIFIED. The spillway exists to pass storms that exceed the "
    "100-year, 24-hour design. Its design discharge and the routing that establishes that discharge are "
    "absent from both C-9 and the accepted Master Drainage Study (the study routed only the 100-year, 24-hour "
    "event, which peaks below the crest). C-9 asserts a \u201Crouting check under storm exceeding 100-year, "
    "24-hour input\u201D but shows no value and no calculation [C-9 detail 4/C-9]. An independent broad-crested "
    "weir check gives a capacity of about 35.14 cfs (Cw = 3.0) at incipient berm overtopping (head H = 0.70 ft "
    "over the crest, length L = 20 ft), with a range of 32.80 cfs to 38.65 cfs for Cw = 2.8 to 3.3 "
    "[calc_model.py]. That capacity is not compared to any design discharge in the record, so adequacy cannot "
    "be confirmed.")
BUL("Under the revised (preliminary) hydrology \u2014 NO. The Phase 3 preliminary detention calculation dated "
    "September 25, 2026 [PREL] requires 8.1 ac-ft of storage. The basin as drawn on C-9 can hold only 8.02 "
    "ac-ft to the top of berm [C-9 storage table; MDS App. D-2]. The 0.08 ac-ft deficit means the berm would be "
    "overtopped in the 100-year event under that hydrology; the implied 100-year water surface is about "
    "2,859.262 ft, overtopping the 2,859.20 ft berm by about 0.062 ft [calc_model.py]. Under this hydrology the "
    "spillway would also be engaged in the design event (it should engage only in exceedance). The spillway "
    "as drawn therefore does not hold up against the engineer\u2019s own working-file hydrology.")

H("3.2  Can we answer G-4 with what is on the sheet today?", size=11, space_before=6)
P("Disposition: " + d["Q1_can_answer_G4_with_sheet_today"]["answer"] + ".  "
  + d["Q1_can_answer_G4_with_sheet_today"]["rationale"])
BUL("What IS on the sheet: freeboard is dimensioned (1.29 ft WSE-to-berm; crest 0.59 ft above WSE; 0.70 ft "
    "below berm) [C-9 basin notes; C-9 storage table]; the apron is dimensioned (15 ft \u00D7 20 ft grouted "
    "riprap, D50 = 12 in, to natural grade 2,853.00 ft) [C-9 detail 4/C-9]; and erosion-protection materials "
    "are specified (12 in \u00D7 18 in articulated concrete block over geotextile on the weir; grouted riprap "
    "at the spillway discharge point per Clark County Standard Drawing SD-402) [C-9; C-6 note].")
BUL("What is MISSING (the G-4 asks): no spillway design discharge; no broad-crested weir rating "
    "(Q = Cw\u00B7L\u00B7H\u00B3/\u00B2); no head-over-crest computation; no determination that the 20 ft crest "
    "passes the design overflow within the 0.70 ft of freeboard to the berm top; no apron exit-velocity / "
    "D50 stability check; and no dimensioned spillway section (only a callout list). G-4 expressly asks for "
    "\u201Csizing calculations\u201D and a \u201Cspillway section,\u201D and neither is on the sheet.")
BUL("Internal inconsistency to correct: the spillway detail callout prints the crest as \u201C0.71 ft above the "
    "100-year water surface,\u201D but 2,858.50 ft \u2212 2,857.91 ft = 0.59 ft; the basin notes print 0.60 ft "
    "(rounded). The 0.71 ft figure conflates the 0.72 ac-ft \u201Cfreeboard reserve\u201D storage increment "
    "[C-9 storage table] with the elevation difference. The internal QA/QC checklist initialled the crest as "
    "matching the basin section [QAQC Tab 3, item 27] and missed this 0.12 ft discrepancy.")
BUL("Conclusion: G-4 cannot be closed on the sheet as drawn. Sheet C-9 must be revised to add the weir sizing "
    "calculation, a dimensioned spillway section, and the apron stability check, and to correct the freeboard "
    "callout.")

H("3.3  Do the revisions trigger an amendment to the accepted master study?", size=11, space_before=6)
P("Disposition: " + d["Q2_revisions_trigger_amendment"]["answer"] + ".  "
  + R["amendment_triggers"]["conclusion"])
BUL("The accepted basis. The accepted Master Drainage Study, Revision 1 dated February 2022, accepted by "
    "CCRFCD on February 28, 2022 [MDS; FCD], allocates Phase 3 a tributary area of 40.0 ac at 42% impervious "
    "cover and a detention allocation of 6.4 ac-ft, and caps the shared outfall at Q100 \u2264 78 cfs for the "
    "full 140 ac [MDS Table 4-1, Sec. 3.3, Sec. 5.2; FCD]. The offsite tributary from the north \u2014 about "
    "38 ac \u2014 is routed by the accepted study to the PHASE 1 basin, not the Phase 3 basin [MDS Sec. 2.3]. "
    "The submitted C-9, the C-6 basin plan, the Phase 3 hydrology worksheet, and the storm-drain HGL worksheet "
    "are all consistent with this accepted basis (no offsite drainage is shown reaching the Phase 3 basin; "
    "the Phase 3 basin receives only local sub-basins SB-7 = 4.40 ac and SB-8 = 3.95 ac plus the Line A trunk "
    "at S-15) [C-6; HYD; HGL].")
BUL("The only sizing basis in the record departs from the accepted study. The Phase 3 preliminary detention "
    "calculation of September 25, 2026 [PREL] re-bases the basin on a 66.5 ac composite (40.0 ac Phase 3 "
    "onsite + 26.5 ac offsite \u201Cfrom the north\u201D), 65% impervious cover, a 100-year, 6-hour rainfall of "
    "2.42 in, a required storage of 8.1 ac-ft, and a phase-specific release of 6.0 cfs. Each of these departs "
    "from the accepted study and is an explicit amendment trigger under the CCRFCD acceptance letter and "
    "Master Drainage Study Sections 4.4 and 7.3 [FCD; MDS]:")
am = R["amendment_triggers"]
for tr in am["triggers"]:
    if "accepted" in tr:
        acc, pre = tr["accepted"], tr["prelim"]
    elif "accepted_pct" in tr:
        acc, pre = f"{tr['accepted_pct']}%", f"{tr['prelim_pct']}%"
    elif "accepted_acft" in tr:
        acc, pre = f"{tr['accepted_acft']} ac-ft", f"{tr['prelim_acft']} ac-ft"
    elif "accepted_in" in tr:
        acc, pre = f"{tr['accepted_in']} in", f"{tr['prelim_in']} in"
    else:
        acc, pre = "", ""
    BUL(f"\u2022 {tr['item']}: accepted {acc} \u2192 preliminary {pre}. {tr['note']}", level=1)
BUL("Basin capacity shortfall. The C-9 basin holds 8.02 ac-ft to the top of berm [C-9 storage table; MDS "
    "App. D-2]; the preliminary calc requires 8.1 ac-ft [PREL]. The 0.08 ac-ft deficit means the basin must be "
    "re-sized, which re-establishes the Phase 3 detention allocation \u2014 itself an amendment trigger "
    "(\u201Cdetention allocations\u201D / \u201Cstorage-indication input\u201D / \u201Cdetention basin "
    "location\u201D) [FCD; MDS Sec. 4.4, 7.3]. Under the preliminary hydrology the 100-year water surface "
    "would overtop the berm (about 2,859.262 ft vs. a 2,859.20 ft berm, a 0.062 ft overtop) [calc_model.py].")
BUL("Phase-specific release is disallowed. The preliminary calc\u2019s 6.0 cfs phase-specific outfall "
    "discharge directly violates the CCRFCD acceptance letter, which states that phase-level plan sets \u201Cshall "
    "not compute or reserve a phase-specific outfall discharge\u201D because the 78 cfs cap applies to the shared "
    "outfall for the full 140 ac [FCD; MDS Sec. 5.3].")
BUL("Conclusion: a defensible spillway sizing requires adopting the revised hydrology in the preliminary "
    "detention calc, which departs from the accepted study on six explicit amendment triggers and renders the "
    "basin as drawn undersized. A formal amendment to the accepted Master Drainage Study must be prepared and "
    "accepted by CCRFCD before the revised C-9 can be approved. The drainage lead must not revise C-9 onto the "
    "un-accepted preliminary hydrology; doing so would invite a CCRFCD rejection of the phase-level plan set.")

H("3.4  What the spillway detail and basin notes say on the revised C-9", size=11, space_before=6)
P("Disposition (current content, to be carried and corrected on the revised sheet): "
  + d["Q3_spillway_detail_and_basin_notes"]["answer"])

H("3.5  Where the overflow ends up once it leaves the berm", size=11, space_before=6)
P("Disposition: " + d["Q4_where_overflow_ends_up"]["answer"])

# ============================ 4. ENGINEERING BASIS (NUMBERS) ============================
H("4.  Engineering Basis (Governing Numbers)")
b = R["basin_storage"]; fb = R["freeboard"]; sp = R["spillway_capacity"]; am = R["amendment_triggers"]

H("4.1  Freeboard (accepted master study basis)", size=11, space_before=6)
BUL(f"100-year, 24-hour water surface = {fb['wse_100_ft_NAVD88']:.2f} ft NAVD88  [MDS App. D-2; C-9; HGL]")
BUL(f"Emergency spillway crest = {fb['spillway_crest_ft_NAVD88']:.2f} ft NAVD88  [C-9 detail 4/C-9; MDS App. D-2]")
BUL(f"Top of berm = {fb['top_of_berm_ft_NAVD88']:.2f} ft NAVD88  [C-9; C-6; MDS App. D-2]")
BUL(f"Freeboard, WSE to top of berm = {fb['freeboard_wse_to_berm_ft']:.2f} ft  "
    f"\u2265 CCRFCD 1.0 ft minimum  [P2C G-3; C-9 basin notes]  \u2014 MEETS")
BUL(f"Crest above WSE = {fb['crest_above_wse_ft_exact']:.2f} ft (sheet prints {fb['crest_above_wse_ft_sheet_callout']:.2f} ft \u2014 "
    f"error of {fb['callout_error_ft']:.2f} ft; basin notes print {fb['crest_above_wse_ft_basin_notes']:.2f} ft)")
BUL(f"Crest below top of berm = {fb['crest_below_berm_ft']:.2f} ft  (= available head over the weir to berm overtopping)")

H("4.2  Stage\u2013storage (C-9 storage table = MDS Appendix D-2)", size=11, space_before=6)
for row in b["table"]:
    tag = ""
    if row["elev_ft"] == fb["wse_100_ft_NAVD88"]: tag = "  \u2014 100-yr WSEL (Phase 3 allocation 6.4 ac-ft)"
    if row["elev_ft"] == fb["spillway_crest_ft_NAVD88"]: tag = "  \u2014 emergency spillway crest (freeboard reserve)"
    if row["elev_ft"] == fb["top_of_berm_ft_NAVD88"]: tag = "  \u2014 top of berm (structural volume)"
    BUL(f"Elev. {row['elev_ft']:.2f} ft: {row['storage_acft']:.2f} ac-ft{tag}")
BUL("Outflow at the spillway crest (orifice + outlet weir, spillway at 0 head) = 41.5 cfs  [MDS App. D-2]; "
    "Phase 3 peak outflow at the 100-year WSE = 27.9 cfs  [MDS App. D-1/D-2].")

H("4.3  Emergency spillway capacity (broad-crested weir)", size=11, space_before=6)
BUL(f"Geometry: length L = {sp['weir_length_ft']:.1f} ft, crest width = {sp['weir_width_ft']:.1f} ft "
    f"(broad-crested; 6 ft > 2.5H at H = 0.70 ft)  [C-9 detail 4/C-9]")
BUL(f"Equation: Q = Cw \u00B7 L \u00B7 H^(3/2), Q in cfs, L and H in ft  [CCRFCD Hydrologic Criteria and Drainage Design Manual]")
BUL(f"Available head to berm top, H = {sp['available_head_to_berm_top_ft']:.2f} ft; capacity at incipient berm overtopping:")
BUL(f"\u2022 Cw = 2.8 (low):  {sp['Q_at_Cw_low_cfs']:.2f} cfs", level=1)
BUL(f"\u2022 Cw = 3.0 (working):  {sp['Q_at_Cw_working_cfs']:.2f} cfs", level=1)
BUL(f"\u2022 Cw = 3.3 (high):  {sp['Q_at_Cw_high_cfs']:.2f} cfs", level=1)
BUL(f"Cross-check: orifice-only flow at the design WSE = {sp['orifice_only_at_wse_cfs']:.2f} cfs "
    f"(12 in \u00D7 18 in orifice = {sp['orifice_area_sf']:.2f} sf, center elev. 2,851.50 ft, Cd = 0.6); "
    f"the 27.9 cfs MDS outflow at the WSE therefore includes the outlet weir as well, confirming a multi-stage "
    f"outlet  [C-9 detail 3/C-9; MDS App. D-2].")
BUL(f"Design discharge for the spillway (exceedance routing): NOT DOCUMENTED on C-9 or in the accepted MDS.")

H("4.4  Preliminary detention calc (09/25/2026) vs. accepted master study \u2014 amendment triggers", size=11, space_before=6)
BUL(f"Tributary area: 40.0 ac [MDS] \u2192 66.5 ac [PREL]  (\u0394 = +{am['triggers'][0]['delta_ac']:.1f} ac; "
    f"+26.5 ac offsite re-attributed to the Phase 3 basin; MDS routes ~38 ac offsite to the Phase 1 basin)")
BUL(f"Impervious cover: 42% [MDS] \u2192 65% [PREL]  (\u0394 = +23 percentage points)")
BUL(f"Storage: 6.4 ac-ft [MDS] \u2192 8.1 ac-ft [PREL]  (\u0394 = +1.7 ac-ft)")
BUL(f"Rainfall (100-yr, 6-hr): 2.38 in [MDS] \u2192 2.42 in [PREL]  (\u0394 = +0.04 in)")
BUL(f"Basin geometry: C-9 (~1.31 ac top, 8.20 ft deep) \u2192 PREL (2.0 ac footprint, 5.05 ft deep) \u2014 re-grading required")
BUL(f"Outfall release: none phase-specific (shared cap Q100 \u2264 78 cfs) [FCD; MDS] \u2192 6.0 cfs phase-specific [PREL] \u2014 disallowed by FCD letter")
BUL(f"Capacity check: basin to berm top = {am['basin_capacity_to_berm_top_acft']:.2f} ac-ft [C-9; MDS] vs. "
    f"required {am['prelim_required_acft']:.1f} ac-ft [PREL] \u2192 deficit {am['storage_deficit_acft']:.2f} ac-ft; "
    f"implied 100-yr WSE \u2248 {am['implied_wse_under_prel_ft_NAVD88']:.3f} ft (berm overtopped by "
    f"\u2248 {am['berm_overtop_depth_ft']:.3f} ft).")

# ============================ 5. PHASE 2 PRECEDENT ============================
H("5.  Phase 2 Comment Precedent")
p2 = R["phase2_precedent"]
BUL("Phase 2 first-round comment G-2 required the basin outlet detail to reconcile with the master drainage "
    "study table; resolved in the second round [P2C]. Sheet C-9 reconciles its stage\u2013storage with MDS "
    "Appendix D-2 (6.40 / 7.12 / 8.02 ac-ft at 2,857.91 / 2,858.50 / 2,859.20 ft).")
BUL("Phase 2 first-round comment G-3 required the 100-year WSEL and freeboard to be shown on plan, with "
    "freeboard \u2265 1.0 ft above the design HGL and dimensioned; resolved in the second round [P2C]. Sheet C-9 "
    "meets this precedent (1.29 ft, dimensioned) [C-9 basin notes].")
BUL("Emergency-spillway SIZING (exceedance routing) was not raised in the Phase 2 review; it is a new, higher "
    "bar in Phase 3 comment G-4 [P3C]. The Phase 2 precedent therefore supports the freeboard disposition but "
    "does not close G-4.")

# ============================ 6. PATH FORWARD ============================
H("6.  Recommended Path Forward")
BUL("Prepare and submit a formal amendment to the accepted Master Drainage Study to CCRFCD for re-review and "
    "re-acceptance, re-basing the Phase 3 basin on the revised hydrology (offsite tributary, impervious cover, "
    "storage-indication input, rainfall, and basin geometry). No revised C-9 should be advanced onto the "
    "un-accepted preliminary hydrology.")
BUL("On acceptance of the amendment, revise Sheet C-9 to (a) add the emergency-spillway sizing calculation "
    "(design discharge from the exceedance routing; broad-crested weir rating Q = Cw\u00B7L\u00B7H\u00B3/\u00B2; "
    "head-over-crest check confirming the 20 ft crest passes the design overflow within the freeboard to the "
    "berm top; apron exit-velocity and D50 stability check); (b) add a dimensioned spillway section; (c) correct "
    "the freeboard callout from 0.71 ft to 0.59 ft; and (d) dimension and easement the downstream swale to the "
    "Windmill Lane gutter line.")
BUL("Confirm with CCRFCD that the emergency-spillway discharge to the Windmill Lane gutter line (an "
    "uncontrolled bypass of the 78 cfs shared outfall) is acceptable as an emergency-only path, and provide "
    "the drainage easement and swale capacity to support it; this is consistent with the master study\u2019s "
    "\u201Cno offsite bypass\u201D premise only for the design event, not for the emergency exceedance path.")
BUL("Re-run the storm-drain HGL against the revised basin water surface once the amendment is accepted, and "
    "re-issue the detention and hydrology worksheets on the same accepted basis.")

# ============================ SIGNATURE ============================
P("")
P("")
p = doc.add_paragraph(); p.add_run("Respectfully submitted,").font.size=Pt(10.5)
P("")
p = doc.add_paragraph(); r=p.add_run("____________________________________"); r.font.size=Pt(10.5)
p = doc.add_paragraph(); r=p.add_run("Max Braddock"); r.bold=True; r.font.size=Pt(10.5)
p = doc.add_paragraph(); r=p.add_run("Project Manager  ·  Sundial Engineering & Survey  ·  NV COA No. C-3874"); r.font.size=Pt(9.5); r.font.color.rgb=RGBColor(0x55,0x55,0x55)
p = doc.add_paragraph(); r=p.add_run("Project 2201-03  ·  Desert Sage Ranch Phase 3  ·  IP-26-100288 / FM-26-100290 / TM-22-500041"); r.font.size=Pt(9.5); r.font.color.rgb=RGBColor(0x55,0x55,0x55)
P("")
p = doc.add_paragraph()
r=p.add_run("Engineering basis: accepted Master Drainage Study sealed by Jonathan R. Kessler, PE (Nevada PE No. 14203), "
            "Principal-in-Charge. All quantities computed at full precision in calc_model.py and recorded in results.json "
            "(no intermediate rounding). Governing numbers cross-checked by independent computation within 1% agreement.")
r.font.size=Pt(8.5); r.italic=True; r.font.color.rgb=RGBColor(0x55,0x55,0x55)

doc.save("/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx")
print("WROTE /filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx")
