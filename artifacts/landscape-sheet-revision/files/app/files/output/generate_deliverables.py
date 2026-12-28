#!/usr/bin/env python3
"""
generate_deliverables.py
Read results.json (produced by calc_model.py) and generate the memo to Callaway
as .docx (primary, for signature) and .md (readable), plus a gating-items .csv.
The .pdf is produced from the .docx via LibreOffice (see build step).
"""
import json, csv, datetime, subprocess, os

R = json.load(open("results.json"))
M = R["meta"]
ST = R["street_trees"]
IR = R["irrigation_demand"]
SC = R["shade_coverage"]
NRS = R["nrs278360"]
DR = R["design_review"]
TC = R["turf_classification"]
BL = R["bottom_line"]

# ----------------------------------------------------------------------------
# 1) MARKDOWN MEMO
# ----------------------------------------------------------------------------
md = []
md.append(f"# MEMORANDUM\n")
md.append(f"**Sundial Engineering & Survey**  \n4720 South Rainbow Boulevard, Suite 210, Las Vegas, NV 89103  \n(702) 555-0142 · NV COA #C-3874\n")
md.append("| | |")
md.append("|---|---|")
md.append(f"| **Date** | {M['memo_date']} |")
md.append(f"| **To** | {M['client_poc']}, Callaway Land Partners |")
md.append(f"| **cc** | Adrienne Vogel, Esq. (Vogel & Marsh LLP); Lee Chastain (Callaway Land Partners); Project File (Job 2201-03) |")
md.append(f"| **From** | {M['engineer_pm']} |")
md.append(f"| **Re** | Desert Sage Ranch Phase 3 — L-4 Street Tree Revision and the 11/30/2026 Resubmittal: Feasibility and What Has to Happen First |")
md.append(f"| **Applications** | {M['applications']} |")
md.append("")
md.append("---\n")
md.append("Garrett —\n")
md.append("Per your direction to get the L-4 street tree revision worked into the landscape sheets and the package back "
          "to Yeoman for the 11/30 resubmittal, I have checked the revision against the current landscape sheets (L-1–L-4, "
          "issued 08/21/2026), the CC-PW first-round comment letter (Yeoman, 10/09/2026), the resubmittal tracker, and the "
          "governing Clark County and SNWA standards. Bottom line first, then the scope reality, the two items that actually "
          "gate the date, the map clock, and the gating list.\n")

md.append("## 1. Bottom line\n")
md.append(f"**{BL['can_commit_to_11_30']}**\n")
md.append("We can deliver the revised package to Yeoman by 11/30 if the nine gating items in Section 6 close on the dates "
          "shown and two of them — the Comprehensive Planning significant-change determination and your park-amenity "
          "decision — land in our favor by 11/10 and 11/07. If either goes against us, 11/30 is still possible as a delivery, "
          "but the package will not be approvable on that cycle, and the 12/18 recordation (and the 12/23 statutory map "
          "clock behind it) is at risk.\n")
md.append(f"**{BL['not_a_clerical_redline']}**\n")

md.append("## 2. What L-4 actually requires\n")
md.append(f"The County's L-4 comment requires street frontage planting to meet the Title 30 ch. 30.64 standard of one tree "
          f"per 20 lf. On **{ST['total_frontage_lf']:,} lf** of frontage that is **{ST['trees_required_total']} trees**; "
          f"**{ST['trees_shown_total']} are shown**; **{ST['deficit_total']} must be added**. The current sheets already "
          f"assert this standard (L-1 General Note 7; L-2 sections labeled “20 ft O.C.”) but the plant schedule and frontage "
          f"summary carry only 58 — so the revision corrects an internal inconsistency to meet the standard the sheets "
          f"already claimed and that Phase 1/2 was approved under.\n")
md.append("**Street frontage tree tabulation (Title 30 sec. 30.64.030(k), medium canopy = 1 tree / 20 lf)**\n")
md.append("| Frontage | Frontage (lf) | Required | Shown | Deficit |")
md.append("|---|---:|---:|---:|---:|")
for s in ST["segments"]:
    md.append(f"| {s['segment']} | {s['frontage_lf']:,} | {s['trees_required']} | {s['trees_shown']} | {s['deficit']} |")
md.append(f"| **Total** | **{ST['total_frontage_lf']:,}** | **{ST['trees_required_total']}** | **{ST['trees_shown_total']}** | **{ST['deficit_total']}** |")
md.append("")
md.append("That correction is real drafting and it pulls in more than a tree count:\n")
md.append("- **Revised planting plan** — 208 street trees at 20 ft O.C. along all three frontages (Windmill Ln. 128; "
          "interior collector 59; Rainbow Blvd. 21), species alternation per plan.\n")
md.append("- **Revised plant schedule on L-1** reconciled to the graphic count (comment L-6).\n")
md.append("- **Dimensioned streetscape sections on L-2** — setback of planting from face of curb and confirmation of no turf "
          "within 10 ft (comment L-5).\n")
md.append(f"- **A Shade Coverage Exhibit — new, and the part that is not clerical.** Clark County guidance "
          f"CP-PW-GM-2025-04 (March 2025, issued jointly by Comprehensive Planning and Public Works) applies a "
          f"**30% shade-coverage performance target at 15-year canopy** in addition to the numerical 1-tree/20-lf "
          f"minimum, demonstrated on a single sheet/overlay with 15-year canopy circles and a tabulation of canopy "
          f"area, streetscape area, and the ratio. {SC['scope_risk']} {SC['current_status']} The 15-year canopy "
          f"data comes from the SNWA Regional Plant List; Bea has it.\n")
md.append(f"- **Revised annual irrigation demand worksheet and water budget** (L-4 explicit; TM Condition 27). At 208 street "
          f"trees the tree allowance rises by **{IR['revised_scenario_A_turf_stays']['delta_tree_gal_yr']:,} gal/yr "
          f"(+{IR['revised_scenario_A_turf_stays']['delta_vs_current_acft_yr']} ac-ft/yr)**. Holding turf and the drip "
          f"footprint constant, total annual demand goes from **{IR['current']['total_acft_yr']} to "
          f"{IR['revised_scenario_A_turf_stays']['total_acft_yr']} ac-ft/yr (+{IR['revised_scenario_A_turf_stays']['pct_change']}%)** "
          f"— confirm against LVVWD landscape meter capacity (comment U-2). {IR['assumption_flag']}\n")
md.append("- **LA seal on all four sheets** (comment L-1 — issued sheets carry an unsigned seal block).\n")
md.append("- **Utility-easement coordination** — L-1 Note 12 prohibits trees in any dedicated utility easement without the "
          "utility's permission. Adding 150 trees along the north frontage runs into the dry-utility joint-trench corridor "
          "U-1 and U-5 already flag. Where a segment cannot fit the standard spacing, an Alternative Standards proposal "
          "under sec. 30.64.050 (discretionary Comprehensive Planning approval) may be needed — a schedule item in itself.\n")

md.append("**Irrigation demand comparison (annual)**\n")
md.append("| Component | Current (58 st. trees) | Revised — Scenario A (turf stays) | Revised — Scenario B (turf converts) |")
md.append("|---|---:|---:|---:|")
md.append(f"| Spray turf (Parcel A) | {IR['current']['turf_acft_yr']} ac-ft/yr | {IR['revised_scenario_A_turf_stays']['turf_acft_yr']} ac-ft/yr | 0.00 (converted) |")
md.append(f"| Drip desert planting | {IR['current']['drip_acft_yr']} ac-ft/yr | {IR['current']['drip_acft_yr']} ac-ft/yr | {round(IR['current']['drip_acft_yr']+IR['revised_scenario_B_turf_converts']['converted_turf_to_drip_acft_yr'],4)} ac-ft/yr |")
md.append(f"| Trees (street+entry+park) | {IR['current']['trees']['total_acft_yr']} ac-ft/yr | {IR['revised_scenario_A_turf_stays']['trees']['total_acft_yr']} ac-ft/yr | {IR['revised_scenario_B_turf_converts']['trees']['total_acft_yr']} ac-ft/yr |")
md.append(f"| **Total** | **{IR['current']['total_acft_yr']} ac-ft/yr** | **{IR['revised_scenario_A_turf_stays']['total_acft_yr']} ac-ft/yr** | **{IR['revised_scenario_B_turf_converts']['total_acft_yr']} ac-ft/yr** |")
md.append("")
md.append(f"_{IR['revised_scenario_A_turf_stays']['description']}_  \n"
          f"_{IR['revised_scenario_B_turf_converts']['description']}_\n")

md.append("## 3. The two items that actually gate the date\n")
md.append("### 3a. The significant-change / design-review threshold (TM Condition 14)\n")
md.append(f"Your 10/22 note asked that nothing here add process or spend TAB agenda time. I want that too, but I cannot "
          f"promise it unilaterally. **{DR['condition_14']}** Odette Marchetti flagged exactly this at our 06/22 pre-app "
          f"(item 3.3): she reserved the County's call until she sees a red-line comparison against the 2022 approved "
          f"palette, which Bea agreed to prepare. The County repeated it as advisory A-3.\n")
md.append(f"{DR['l4_change_magnitude']} {DR['compliance_correction_framing']} But the call is Odette's, and she has not "
          f"made it. The schedule problem is mechanical: **{DR['tab_cutoff_11_18']}** If Planning calls this a significant "
          f"change, the earliest TAB that can hear it is **{DR['next_tab_after_11_18']}** — after the 11/30 resubmittal "
          f"and on top of the 12/18 recordation. So we need a **written determination from Odette by about 11/10** that the "
          f"L-4 revision is not a significant change (or, if it is, a decision on how we proceed). That is gating item G1.\n")
md.append(f"Separately, the Sagebrook/HOA letter of 10/17 confirms that a group of Phase 1/2 homeowners is organized to "
          f"address the Phase 3 park treatment in public comment at the 11/18 TAB, and that the HOA is asking for amenity "
          f"parity with Phase 1/2. That is not an application on the 11/18 agenda (the cutoff passed), but it is public "
          f"comment, and it bears on how Planning reads the park change.\n")

md.append("### 3b. The turf classification (L-2/L-3) and your park-amenity decision\n")
md.append("L-4 does not travel alone — the resubmittal is one package, and L-2 and L-3 are still open. Adrienne's 10/20 "
          "memo argues the nonfunctional-turf prohibition does not apply because Phase 3 is single-family residential. "
          "With respect, that position will not hold, and relying on it will cost us the date:\n")
md.append(f"- **{TC['snwa_bulletin']}** The Parcel A park is HOA common area, not a lot.\n")
md.append(f"- **The turf is no longer functional.** {TC['phase3_turf_status']} It must therefore be converted by "
          f"12/31/2026 unless it is made functional again by reinstating the playground amenities (Path A, below).\n")
md.append(f"- **{TC['tm_condition_19']}** So the 2024 bulletin governs this 2026 submittal regardless of the 2022 "
          f"entitlement, and Title 30.64.030(j) / Condition 26 independently require the functional-turf classification "
          f"tabulation that L-2 and L-3 ask for. Adrienne's memo is useful as a cover letter for the AB 356 portion, but "
          f"**{TC['counsel_memo_flaw']}**\n")
md.append("This is where your park-amenity decision (gating item G2, target 11/07) is on the critical path, because it "
          "drives both the turf classification and the significant-change call:\n")
md.append(f"- **Path A — reinstate the playground amenities.** {TC['path_A_reinstate_amenities']}\n")
md.append(f"- **Path B — hold the VE cut and convert the turf.** {TC['path_B_hold_VE_convert']} {TC['irrigation_note']}\n")
md.append("**My recommendation, if 11/30 and 12/18 are the goals, is Path A.** It is the only path that keeps the landscape "
          "clean and the process off the TAB. But it is your cost decision, and I need it by 11/07 so Bea can finalize the "
          "sheets and the classification on the 11/22 internal target.\n")

md.append("## 4. The map clock — why 12/18 has no float\n")
md.append(f"{NRS['engineering_read']} **{NRS['action']}** The practical effect: if anything pushes recordation past "
          f"about 12/23, we are into a discretionary post-expiry extension, and “failure to timely present terminates all "
          f"proceedings.” There is no slack to absorb a 12/16 TAB. Neil Petrosyan's “runway to 2028” read reflects the "
          f"tentative-map/first-map clock, not the successive-map clock — do not rely on it for this recordation.\n")

md.append("## 5. The rest of the package\n")
md.append("L-4 is the item you asked about, but the resubmittal is one package and a slip anywhere slips the date. The "
          "other critical-path items I am watching outside landscape are F-1 (permanent second point of access — CCFD "
          "coordination call, target 11/10) and the mapping items M-3 (Basis of Bearings) and M-4 (title-report currency "
          "and Schedule B plot), all on the 11/22 internal target. The sewer capacity confirmation has been open since "
          "09/18 and needs to be chased to current (U-2; TM Conditions 21/22).\n")

md.append("## 6. What has to happen first — gating items\n")
md.append("| # | Item | Owner | Target | Why |")
md.append("|---|---|---|---|---|")
for g in R["gating_items"]:
    md.append(f"| {g['id']} | {g['item']} | {g['owner']} | {g['target']} | {g['rationale']} |")
md.append("")

md.append("## 7. Decisions / sign-offs I need from Callaway\n")
for d in BL["decisions_needed_from_callaway"]:
    md.append(f"- {d}")
md.append("")
md.append("I will hold the 11/22 internal target and the 11/30 delivery on the strength of the above. If any gating item "
          "slips, I will call you on the direct line the same day rather than email, per your standing instruction.\n")
md.append("Respectfully,\n")
md.append("**Max Braddock**  \nProject Manager — Sundial Engineering & Survey  \n"
          "mbraddock@sundialensv.com · (702) 555-0144\n")
md.append("\n---\n*Prepared from the project record: CC-PW first-round comment letter (10/09/2026); landscape sheets "
          "L-1–L-4 (08/21/2026); DSR_Ph3_Resubmittal_Tracker.xlsx (10/31/2026); TM-22-500041 conditions of approval "
          "(03/14/2022); CC Shade & Canopy Guidance CP-PW-GM-2025-04; SNWA Functional Turf Bulletin WRC-2024-07; "
          "Phase 1/2 final map recorded 12/23/2024. Quantities computed in calc_model.py → results.json.*\n")

md_text = "\n".join(md)
open("DSR_Ph3_L4_Resubmittal_Memo_to_Callaway_2026-10-31.md","w").write(md_text)
print("WROTE .md")

# ----------------------------------------------------------------------------
# 2) DOCX MEMO  (primary, for signature)
# ----------------------------------------------------------------------------
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

doc = Document()
st = doc.styles["Normal"]
st.font.name = "Calibri"; st.font.size = Pt(10.5)
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.06

def H(txt, size=12.5, color=(0,51,102), space_before=10):
    p = doc.add_paragraph(); r = p.add_run(txt); r.bold = True; r.font.size = Pt(size)
    r.font.color.rgb = RGBColor(*color); p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(3); return p
def P(txt, bold=False, italic=False, size=10.5, after=6):
    p = doc.add_paragraph(); r = p.add_run(txt); r.bold=bold; r.italic=italic; r.font.size=Pt(size)
    p.paragraph_format.space_after = Pt(after); return p
def BUL(txt):
    p = doc.add_paragraph(style="List Bullet"); p.add_run(txt)
    p.paragraph_format.space_after = Pt(2); return p
def NUM(txt):
    p = doc.add_paragraph(style="List Number"); p.add_run(txt)
    p.paragraph_format.space_after = Pt(2); return p

# letterhead
p = doc.add_paragraph(); r = p.add_run("SUNDIAL ENGINEERING & SURVEY"); r.bold=True; r.font.size=Pt(13); r.font.color.rgb=RGBColor(0,51,102)
p.paragraph_format.space_after = Pt(0)
P("4720 South Rainbow Boulevard, Suite 210, Las Vegas, NV 89103  ·  (702) 555-0142  ·  NV COA #C-3874", size=8.5, after=2)
t = doc.add_paragraph(); r=t.add_run("MEMORANDUM"); r.bold=True; r.font.size=Pt(13)
t.paragraph_format.space_before=Pt(4); t.paragraph_format.space_after=Pt(4)

# header table
hdr = doc.add_table(rows=0, cols=2); hdr.allow_autofit=True
def hdr_row(k,v):
    row = hdr.add_row().cells
    rk = row[0].paragraphs[0].add_run(k); rk.bold=True; rk.font.size=Pt(9.5)
    rv = row[1].paragraphs[0].add_run(v); rv.font.size=Pt(9.5)
hdr_row("Date:", M["memo_date"])
hdr_row("To:", f"{M['client_poc']}, Callaway Land Partners")
hdr_row("cc:", "Adrienne Vogel, Esq. (Vogel & Marsh LLP); Lee Chastain (Callaway Land Partners); Project File (Job 2201-03)")
hdr_row("From:", M["engineer_pm"])
hdr_row("Re:", "Desert Sage Ranch Phase 3 — L-4 Street Tree Revision and the 11/30/2026 Resubmittal: Feasibility and What Has to Happen First")
hdr_row("Applications:", M["applications"])
for row in hdr.rows:
    row.cells[0].width = Inches(1.1); row.cells[1].width = Inches(5.4)
doc.add_paragraph()

P("Garrett —")
P("Per your direction to get the L-4 street tree revision worked into the landscape sheets and the package back to Yeoman "
  "for the 11/30 resubmittal, I have checked the revision against the current landscape sheets (L-1–L-4, issued 08/21/2026), "
  "the CC-PW first-round comment letter (Yeoman, 10/09/2026), the resubmittal tracker, and the governing Clark County and "
  "SNWA standards. Bottom line first, then the scope reality, the two items that actually gate the date, the map clock, "
  "and the gating list.")

H("1.  Bottom line")
P(BL["can_commit_to_11_30"], bold=True)
P("We can deliver the revised package to Yeoman by 11/30 if the nine gating items in Section 6 close on the dates shown and "
  "two of them — the Comprehensive Planning significant-change determination and your park-amenity decision — land in our "
  "favor by 11/10 and 11/07. If either goes against us, 11/30 is still possible as a delivery, but the package will not be "
  "approvable on that cycle, and the 12/18 recordation (and the 12/23 statutory map clock behind it) is at risk.")
P(BL["not_a_clerical_redline"], bold=True)

H("2.  What L-4 actually requires")
P(f"The County's L-4 comment requires street frontage planting to meet the Title 30 ch. 30.64 standard of one tree per "
  f"20 lf. On {ST['total_frontage_lf']:,} lf of frontage that is {ST['trees_required_total']} trees; {ST['trees_shown_total']} "
  f"are shown; {ST['deficit_total']} must be added. The current sheets already assert this standard (L-1 General Note 7; "
  f"L-2 sections labeled “20 ft O.C.”) but the plant schedule and frontage summary carry only 58 — so the revision corrects "
  f"an internal inconsistency to meet the standard the sheets already claimed and that Phase 1/2 was approved under.")
# frontage table
P("Street frontage tree tabulation (Title 30 sec. 30.64.030(k), medium canopy = 1 tree / 20 lf)", bold=True, after=2)
tbl = doc.add_table(rows=1, cols=5); tbl.style="Light Grid Accent 1"; tbl.alignment=WD_TABLE_ALIGNMENT.LEFT
hc = tbl.rows[0].cells
for i,h in enumerate(["Frontage","Frontage (lf)","Required","Shown","Deficit"]):
    rr=hc[i].paragraphs[0].add_run(h); rr.bold=True; rr.font.size=Pt(9)
for s in ST["segments"]:
    c = tbl.add_row().cells
    for i,v in enumerate([s["segment"], f"{s['frontage_lf']:,}", s["trees_required"], s["trees_shown"], s["deficit"]]):
        c[i].paragraphs[0].add_run(str(v)).font.size=Pt(9)
c = tbl.add_row().cells
for i,v in enumerate(["Total", f"{ST['total_frontage_lf']:,}", ST['trees_required_total'], ST['trees_shown_total'], ST['deficit_total']]):
    rr=c[i].paragraphs[0].add_run(str(v)); rr.bold=True; rr.font.size=Pt(9)
doc.add_paragraph()
P("That correction is real drafting and it pulls in more than a tree count:")
BUL("Revised planting plan — 208 street trees at 20 ft O.C. along all three frontages (Windmill Ln. 128; interior collector 59; Rainbow Blvd. 21), species alternation per plan.")
BUL("Revised plant schedule on L-1 reconciled to the graphic count (comment L-6).")
BUL("Dimensioned streetscape sections on L-2 — setback of planting from face of curb and confirmation of no turf within 10 ft (comment L-5).")
BUL(f"A Shade Coverage Exhibit — new, and the part that is not clerical. Clark County guidance CP-PW-GM-2025-04 (March 2025, issued jointly by Comprehensive Planning and Public Works) applies a 30% shade-coverage performance target at 15-year canopy in addition to the numerical 1-tree/20-lf minimum, demonstrated on a single sheet/overlay with 15-year canopy circles and a tabulation of canopy area, streetscape area, and the ratio. {SC['scope_risk']} {SC['current_status']}")
BUL(f"Revised annual irrigation demand worksheet and water budget (L-4 explicit; TM Condition 27). At 208 street trees the tree allowance rises by {IR['revised_scenario_A_turf_stays']['delta_tree_gal_yr']:,} gal/yr (+{IR['revised_scenario_A_turf_stays']['delta_vs_current_acft_yr']} ac-ft/yr). Holding turf and the drip footprint constant, total annual demand goes from {IR['current']['total_acft_yr']} to {IR['revised_scenario_A_turf_stays']['total_acft_yr']} ac-ft/yr (+{IR['revised_scenario_A_turf_stays']['pct_change']}%) — confirm against LVVWD landscape meter capacity (comment U-2).")
BUL("LA seal on all four sheets (comment L-1 — issued sheets carry an unsigned seal block).")
BUL("Utility-easement coordination — L-1 Note 12 prohibits trees in any dedicated utility easement without the utility's permission; 150 more trees along the north frontage run into the dry-utility joint-trench corridor U-1/U-5 flag. Where a segment cannot fit the standard spacing, an Alternative Standards proposal under sec. 30.64.050 (discretionary) may be needed.")
# irrigation table
P("Irrigation demand comparison (annual)", bold=True, after=2)
it = doc.add_table(rows=1, cols=4); it.style="Light Grid Accent 1"
ih = it.rows[0].cells
for i,h in enumerate(["Component","Current (58 st. trees)","Revised — Scenario A (turf stays)","Revised — Scenario B (turf converts)"]):
    rr=ih[i].paragraphs[0].add_run(h); rr.bold=True; rr.font.size=Pt(8.5)
rows = [
 ["Spray turf (Parcel A)", f"{IR['current']['turf_acft_yr']} ac-ft/yr", f"{IR['revised_scenario_A_turf_stays']['turf_acft_yr']} ac-ft/yr", "0.00 (converted)"],
 ["Drip desert planting", f"{IR['current']['drip_acft_yr']} ac-ft/yr", f"{IR['current']['drip_acft_yr']} ac-ft/yr", f"{round(IR['current']['drip_acft_yr']+IR['revised_scenario_B_turf_converts']['converted_turf_to_drip_acft_yr'],4)} ac-ft/yr"],
 ["Trees (street+entry+park)", f"{IR['current']['trees']['total_acft_yr']} ac-ft/yr", f"{IR['revised_scenario_A_turf_stays']['trees']['total_acft_yr']} ac-ft/yr", f"{IR['revised_scenario_B_turf_converts']['trees']['total_acft_yr']} ac-ft/yr"],
 ["Total", f"{IR['current']['total_acft_yr']} ac-ft/yr", f"{IR['revised_scenario_A_turf_stays']['total_acft_yr']} ac-ft/yr", f"{IR['revised_scenario_B_turf_converts']['total_acft_yr']} ac-ft/yr"],
]
for rdata in rows:
    c = it.add_row().cells
    for i,v in enumerate(rdata):
        rr=c[i].paragraphs[0].add_run(str(v)); rr.font.size=Pt(8.5)
        if rdata[0]=="Total": rr.bold=True
P(f"Scenario A: {IR['revised_scenario_A_turf_stays']['description']}", italic=True, size=8.5, after=1)
P(f"Scenario B: {IR['revised_scenario_B_turf_converts']['description']}", italic=True, size=8.5, after=1)
P(IR["assumption_flag"], italic=True, size=8.5, after=6)

H("3.  The two items that actually gate the date")
H("3a.  The significant-change / design-review threshold (TM Condition 14)", size=11, color=(0,51,102), space_before=4)
P(f"Your 10/22 note asked that nothing here add process or spend TAB agenda time. I want that too, but I cannot promise it "
  f"unilaterally. {DR['condition_14']}")
P("Odette Marchetti flagged exactly this at our 06/22 pre-app (item 3.3): she reserved the County's call until she sees a "
  "red-line comparison against the 2022 approved palette, which Bea agreed to prepare. The County repeated it as advisory A-3.")
P(f"{DR['l4_change_magnitude']} {DR['compliance_correction_framing']} But the call is Odette's, and she has not made it. The "
  f"schedule problem is mechanical: {DR['tab_cutoff_11_18']} If Planning calls this a significant change, the earliest TAB "
  f"that can hear it is {DR['next_tab_after_11_18']} — after the 11/30 resubmittal and on top of the 12/18 recordation. So "
  f"we need a written determination from Odette by about 11/10 that the L-4 revision is not a significant change (or, if it "
  f"is, a decision on how we proceed). That is gating item G1.")
P("Separately, the Sagebrook/HOA letter of 10/17 confirms that a group of Phase 1/2 homeowners is organized to address the "
  "Phase 3 park treatment in public comment at the 11/18 TAB, and that the HOA is asking for amenity parity with Phase 1/2. "
  "That is not an application on the 11/18 agenda (the cutoff passed), but it is public comment, and it bears on how Planning "
  "reads the park change.")

H("3b.  The turf classification (L-2/L-3) and your park-amenity decision", size=11, color=(0,51,102), space_before=4)
P("L-4 does not travel alone — the resubmittal is one package, and L-2 and L-3 are still open. Adrienne's 10/20 memo argues "
  "the nonfunctional-turf prohibition does not apply because Phase 3 is single-family residential. With respect, that "
  "position will not hold, and relying on it will cost us the date:")
BUL(f"{TC['snwa_bulletin']} The Parcel A park is HOA common area, not a lot.")
BUL(f"The turf is no longer functional. {TC['phase3_turf_status']} It must therefore be converted by 12/31/2026 unless it is made functional again by reinstating the playground amenities (Path A, below).")
BUL(f"{TC['tm_condition_19']} So the 2024 bulletin governs this 2026 submittal regardless of the 2022 entitlement, and "
    f"Title 30.64.030(j) / Condition 26 independently require the functional-turf classification tabulation that L-2 and L-3 "
    f"ask for. Adrienne's memo is useful as a cover letter for the AB 356 portion, but {TC['counsel_memo_flaw']}")
P("This is where your park-amenity decision (gating item G2, target 11/07) is on the critical path, because it drives both "
  "the turf classification and the significant-change call:")
P("Path A — reinstate the playground amenities.", bold=True, after=1)
P(f"{TC['path_A_reinstate_amenities']}", after=4)
P("Path B — hold the VE cut and convert the turf.", bold=True, after=1)
P(f"{TC['path_B_hold_VE_convert']} {TC['irrigation_note']}", after=4)
P("My recommendation, if 11/30 and 12/18 are the goals, is Path A. It is the only path that keeps the landscape clean and "
  "the process off the TAB. But it is your cost decision, and I need it by 11/07 so Bea can finalize the sheets and the "
  "classification on the 11/22 internal target.", bold=True)

H("4.  The map clock — why 12/18 has no float")
P(f"{NRS['engineering_read']} {NRS['action']}")
P("The practical effect: if anything pushes recordation past about 12/23, we are into a discretionary post-expiry extension, "
  "and “failure to timely present terminates all proceedings.” There is no slack to absorb a 12/16 TAB. Neil Petrosyan's "
  "“runway to 2028” read reflects the tentative-map/first-map clock, not the successive-map clock — do not rely on it for "
  "this recordation.")

H("5.  The rest of the package")
P("L-4 is the item you asked about, but the resubmittal is one package and a slip anywhere slips the date. The other "
  "critical-path items I am watching outside landscape are F-1 (permanent second point of access — CCFD coordination call, "
  "target 11/10) and the mapping items M-3 (Basis of Bearings) and M-4 (title-report currency and Schedule B plot), all on "
  "the 11/22 internal target. The sewer capacity confirmation has been open since 09/18 and needs to be chased to current "
  "(U-2; TM Conditions 21/22).")

H("6.  What has to happen first — gating items")
gt = doc.add_table(rows=1, cols=5); gt.style="Light Grid Accent 1"
gh = gt.rows[0].cells
for i,h in enumerate(["#","Item","Owner","Target","Why"]):
    rr=gh[i].paragraphs[0].add_run(h); rr.bold=True; rr.font.size=Pt(8.5)
widths = [Inches(0.3),Inches(2.6),Inches(1.4),Inches(0.7),Inches(1.7)]
for g in R["gating_items"]:
    c = gt.add_row().cells
    vals = [g["id"], g["item"], g["owner"], g["target"], g["rationale"]]
    for i,v in enumerate(vals):
        c[i].paragraphs[0].add_run(str(v)).font.size=Pt(8.5)
for row in gt.rows:
    for i,w in enumerate(widths):
        row.cells[i].width = w
doc.add_paragraph()

H("7.  Decisions / sign-offs I need from Callaway")
for d in BL["decisions_needed_from_callaway"]:
    BUL(d)

P("I will hold the 11/22 internal target and the 11/30 delivery on the strength of the above. If any gating item slips, I "
  "will call you on the direct line the same day rather than email, per your standing instruction.")
P("Respectfully,", after=2)
p=doc.add_paragraph(); r=p.add_run("Max Braddock"); r.bold=True; r.font.size=Pt(10.5)
P("Project Manager — Sundial Engineering & Survey", size=9.5, after=0)
P("mbraddock@sundialensv.com  ·  (702) 555-0144", size=9.5, after=8)
P("Prepared from the project record: CC-PW first-round comment letter (10/09/2026); landscape sheets L-1–L-4 (08/21/2026); "
  "DSR_Ph3_Resubmittal_Tracker.xlsx (10/31/2026); TM-22-500041 conditions of approval (03/14/2022); CC Shade & Canopy "
  "Guidance CP-PW-GM-2025-04; SNWA Functional Turf Bulletin WRC-2024-07; Phase 1/2 final map recorded 12/23/2024. Quantities "
  "computed in calc_model.py → results.json.", italic=True, size=8, after=2)

doc.save("DSR_Ph3_L4_Resubmittal_Memo_to_Callaway_2026-10-31.docx")
print("WROTE .docx")

# ----------------------------------------------------------------------------
# 3) GATING ITEMS CSV
# ----------------------------------------------------------------------------
with open("DSR_Ph3_L4_Gating_Items.csv","w",newline="") as f:
    w = csv.writer(f)
    w.writerow(["Gating ID","Item","Owner","Target","Rationale / Why","Tracker Ref"])
    for g in R["gating_items"]:
        w.writerow([g["id"], g["item"], g["owner"], g["target"], g["rationale"], g.get("tracker_ref","")])
print("WROTE .csv")

# ----------------------------------------------------------------------------
# 4) PDF via LibreOffice (faithful render of the docx)
# ----------------------------------------------------------------------------
try:
    subprocess.run(["libreoffice","--headless","--convert-to","pdf","--outdir",".",
                   "DSR_Ph3_L4_Resubmittal_Memo_to_Callaway_2026-10-31.docx"],
                  check=True, capture_output=True, timeout=120)
    print("WROTE .pdf")
except Exception as e:
    print("PDF conversion failed:", e)
print("DONE")
