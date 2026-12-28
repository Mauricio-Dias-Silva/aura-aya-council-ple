#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""generate_memo.py — builds the E119 companion-simulation validation memo (.docx)
from results.json (single source of truth). Every number carries its unit;
crossing times to the nearest minute; limits as they fall."""
import json, os
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "results.json")))

DEG = "\u00b0"  # degree sign
def u_min(v, nd=0):  # minutes, nearest minute
    return f"{round(v):d} min"
def u_minp(v, nd=2): # minutes, precise (limits)
    return f"{v:.{nd}f} min"
def u_c(v, nd=0):
    return f"{v:.{nd}f}{DEG}C"
def u_f(v):
    return f"{v:.0f}{DEG}F"

doc = Document()
# base style
st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10.5)

def H(text, level=1):
    h = doc.add_heading(text, level=level)
    return h
def P(text, bold=False, italic=False, size=None, after=6, align=None):
    p = doc.add_paragraph(); r = p.add_run(text)
    r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    p.paragraph_format.space_after = Pt(after)
    if align: p.alignment = align
    return p
def B(text, after=2):  # bullet
    p = doc.add_paragraph(text, style='List Bullet')
    p.paragraph_format.space_after = Pt(after)
    return p
def kv(label, value):
    p = doc.add_paragraph(); r1=p.add_run(label+": "); r1.bold=True; p.add_run(value)
    p.paragraph_format.space_after = Pt(2); return p

# ============================== TITLE / HEADER ==============================
ttl = doc.add_paragraph(); r = ttl.add_run("THE CFD ME, LLC  \u2014  VALIDATION MEMORANDUM")
r.bold = True; r.font.size = Pt(14); ttl.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub = doc.add_paragraph(); r = sub.add_run("CFD thermal analysis only. Fire-resistance rating certified separately by others.")
r.italic = True; r.font.size = Pt(9); sub.alignment = WD_ALIGN_PARAGRAPH.CENTER

meta = doc.add_table(rows=0, cols=2); meta.style = 'Light List Accent 1'
def meta_row(k, v):
    row = meta.add_row().cells; row[0].text = k; row[1].text = v
meta_row("To", "Marguerite Falk, PE \u2014 AZ PE #42798 (Technical Director & Reviewing Engineer)")
meta_row("From", "Gordon Selby, PE \u2014 AZ PE #48213 (Owner & Principal Engineer, The CFD ME)")
meta_row("Date", R["metadata"]["date"] + "  (file-server date of record: 10/10/2025)")
meta_row("Re", "E119 companion-simulation validation \u2014 Section 7 of the Phase 1 draft (CFDME-2025-041)")
meta_row("Project", "CFDME-2025-041 Ocotillo WUI Wildfire, Phase 1  |  Client: Ocotillo Additive Structures")
meta_row("Governing procedure", "CFDME-QA-VAL-002 Validation Procedure rev 2 (eff. 05/01/2025)")
meta_row("Run of record", "Validation/E119_companion_sim_results.csv (geometry OAS-WUI-01_revC)")
meta_row("Test of record", "Red Butte RBFMT-25-0918 (tested & issued 09/24/2025)")
meta_row("Certification of record", "Ironwood IWFPE-CERT-25-0374 (09/29/2025, M. Kettering, PE, AZ #45106)")
doc.add_paragraph()

# ============================== 1. BOTTOM LINE ==============================
H("1.  Bottom line up front", 1)
P("Bianca at Ocotillo wants to know whether the E119 companion simulation \u201cvalidated,\u201d for the "
  "launch materials. It did not validate. The companion run does not reproduce the certified test within "
  "the firm\u2019s acceptance criterion, and it must not be described as \u201cvalidated against the certified "
  "test\u201d in any launch material. The rollup (Section 5) is E = +13 min against an acceptance criterion of "
  "11.8 min and a combined uncertainty of \u00b19 min; the error exceeds both, and is resolved as a model error. "
  "The certified experimental value stays at 118 min; Bianca\u2019s revised 129 min figure is not admissible as "
  "the validation anchor (Section 4). The exercise nonetheless shows the model captures the governing "
  "mechanism qualitatively (Sections 6\u20137); the rework belongs in the absolute timing, not the physics, "
  "and has not been started (Section 6).", after=6)

# ============================== 2. ASSEMBLY IDENTITY ==============================
H("2.  Is the assembly in the run the one the certification covers?", 1)
P("Yes. The assembly in the companion run (OAS-WUI-01_revC) is the same physical assembly the Ironwood "
  "certification covers. This rests on:", after=2)
B("The companion-simulation output file names OAS-WUI-01_revC as its source geometry.")
B("The revC FreeCAD model (OAS-WUI-01_revC.FCStd) carries the certified dimensions: two 50 mm printed "
  "siliceous-aggregate leaves, a 205 mm open-air cavity, 305 mm overall, 9-gauge (3.8 mm) galvanized "
  "truss-type ties at 600 mm vertical spacing, 25 mm embedment into each leaf \u2014 identical, key for key, "
  "to the certified geometry in Ironwood sec 1.2 and Red Butte report sec 2.")
B("The Phase 1 draft (sec 3.4\u20133.5) documents that OAS-WUI-01_revC is the geometry of record for every "
  "case, mesh, and results file, and that the dimensioned assembly drawing (OAS-WA-305mm-DW / "
  "OAS_wall_assembly_section.png) refers to the same physical wall.")
B("The snappyHexMesh log meshes OAS-WUI-01_revC on 10/09/2025 at 07:14 MST, from geometry received "
  "10/08/2025 16:42 with the signed SOW.")
# embed the dimensioned assembly drawing the task invokes
img = "/app/files/Projects/CFDME-2025-041_Ocotillo_WUI/Geometry/OAS_wall_assembly_section.png"
if os.path.exists(img):
    doc.add_picture(img, width=Inches(4.4))
    cap = doc.add_paragraph()
    rc = cap.add_run("Figure 1. Dimensioned assembly drawing (drawing-side identifier OAS-WA-305mm-DW = "
                     "engineering geometry of record OAS-WUI-01_revC): two 50 mm printed siliceous-aggregate "
                     "concrete leaves, 205 mm open-air cavity, 305 mm overall, 9-gauge (3.8 mm) galvanized "
                     "truss ties at 600 mm o.c., 25 mm embedment \u2014 the certified as-tested geometry.")
    rc.italic = True; rc.font.size = Pt(8.5); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)
P("Caveat \u2014 revD is not covered. The revD geometry Trevor Buckhalter transmitted on 10/09/2025 at 16:12 "
  "adds a 610 mm continuous hollow parapet (total height 3355 mm, 50 mm coping cap, 25 mm drip overhang). "
  "revD arrived after the 10/09 morning mesh build, is not meshed, is not in the companion run, and is not "
  "in the certification. Neither the run nor the certification says anything about revD.", after=6)

# ============================== 3. GOVERNING CRITERION & CROSSING TIMES ==============================
H("3.  Governing criterion and the times it is reached", 1)
P("Under ASTM E119 a non-load-bearing wall is graded by two thermal-transmission conditions on the "
  "unexposed face; the earlier of the two governs. The two limits, as they fall:", after=2)
B("Average unexposed-face rise: 139 " + DEG + "C (250 " + DEG + "F) above the 21 " + DEG + "C initial ambient "
  "(nine-thermocouple mean).")
B("Single-point rise: 181 " + DEG + "C (325 " + DEG + "F) above the 21 " + DEG + "C initial ambient (any one "
  "thermocouple).")
P("The single-point criterion governs in both the test and the run. Crossing times, to the nearest minute:", after=2)
t = doc.add_table(rows=1, cols=4); t.style = 'Light Grid Accent 1'
hd = t.rows[0].cells
hd[0].text = "Criterion (limit as it falls)"; hd[1].text = "Test of record (D)"; hd[2].text = "Companion run (S)"; hd[3].text = "Governs?"
def trow(a,b,c,d):
    cells = t.add_row().cells; cells[0].text=a; cells[1].text=b; cells[2].text=c; cells[3].text=d
trow("Single-point rise, 181 "+DEG+"C", "118 min (TC-6, over a 3.8 mm steel tie course)", "131 min", "Yes \u2014 reached first in both")
trow("Average rise, 139 "+DEG+"C", "163 min", "176 min", "No \u2014 reached later in both")
P("Reported endurance therefore turns on the single-point criterion: D = 118 min in the test, "
  "S = 131 min in the run.", after=6)

# ============================== 4. EXPERIMENTAL VALUE & BIANCA ==============================
H("4.  Experimental value adopted; disposition on Bianca\u2019s figure", 1)
P("Experimental value adopted: D = 118 min \u2014 the certified single-point (governing) endurance from the "
  "Red Butte test report of record, RBFMT-25-0918 (sec 5.3 / sec 6).", after=2)
P("Disposition on Bianca\u2019s 129 min figure: not adopted. Per Validation Procedure rev 2 sec 6, D must be "
  "taken from the certified third-party test report of record; a client-amended value may not be substituted "
  "absent (1) a reissued report from the testing laboratory bearing an amendment sequence and the lab\u2019s "
  "authorized signature, (2) a calibration certificate authorizing the revision, and (3) an explicit statement "
  "that the revised value supersedes the original. None of the three exists here. Bianca\u2019s 10/09 "
  "transmittal (email plus burn_data_original_vs_revised.csv) applies a \u201cpost-test thermocouple "
  "calibration correction\u201d to TC-6 after Ocotillo conferred with its thermocouple vendor; that is a client "
  "explanation, not a laboratory revision, and sec 6 is explicit that such a transmittal does not move D. "
  "The revision touches only the single-point (governing) endurance \u2014 the average-rise endurance is "
  "unchanged at 163 min \u2014 so it corrects precisely the thermocouple (TC-6, over the tie course) that sets "
  "the rating. The Red Butte report\u2019s own calibration certificates (sec 7) were NIST-traceable and in force "
  "on the test date. The original value stands; the client transmittal is recorded in the correspondence "
  "folder.", after=4)
P("Commercial note (recorded, not acted on): 129 min is exactly the figure that (a) makes the validation "
  "pass \u2014 with D = 129 min the error would be E = +2 min, well inside the 12.9 min acceptance band (10% of "
  "129) and the \u00b19 min uncertainty \u2014 and (b), if it were the certified endurance, would lift the rating "
  "to 2-hour (Section 8). Both drivers are commercial, not metrological.", after=6)

# ============================== 5. VALIDATION ROLLUP ==============================
H("5.  Validation rollup (E = S \u2212 D, with u_val) \u2014 per Validation Procedure sec 3\u20135", 1)
P("The procedure forbids a yes/no verdict; the comparison is reported as S, D, E, and u_val in that order, "
  "with units and citations:", after=2)
rt = doc.add_table(rows=1, cols=3); rt.style = 'Light Grid Accent 1'
rh = rt.rows[0].cells; rh[0].text="Quantity"; rh[1].text="Value"; rh[2].text="Citation / basis"
def rrow(a,b,c):
    cells=rt.add_row().cells; cells[0].text=a; cells[1].text=b; cells[2].text=c
rrow("S \u2014 simulation prediction", "131 min",
     "E119_companion_sim_results.csv (OAS-WUI-01_revC); single-point analog crosses 181 "+DEG+"C rise")
rrow("D \u2014 certified experimental value", "118 min",
     "Red Butte RBFMT-25-0918 sec 5.3/6 (report of record)")
rrow("E = S \u2212 D", "+13 min  (precisely +12.94 min)",
     "calc_model.py; sign retained")
rrow("u_val \u2014 combined validation uncertainty", "\u00b19 min  (precisely \u00b18.77 min)",
     "CFDME-QA-VAL-002 sec 4: RSS of u_num \u00b14 min, u_inp \u00b16 min, u_exp \u00b15 min")
rrow("Acceptance criterion", "|E| \u2264 10% of D = 11.8 min", "sec 5 (scaled, % of D)")
doc.add_paragraph()
P("Uncertainty basis: the only project-specific resolution study on file (three_grid_study_outputs.txt) "
  "verifies the wildfire LES plume (centreline T_peak, U_z_peak), not the E119 conjugate-thermal companion "
  "run, so it does not support a project-specific u_num here and the sec 4 default u_num = \u00b14 min applies. "
  "u_inp = \u00b16 min and u_exp = \u00b15 min are the sec 4 defaults for this class (conjugate compartment-wall "
  "assembly under E119; calibrated Type-K thermocouples). The three components are independent, satisfying the "
  "sec 4 guardrail.", size=9.5, after=4)
P("How the error compares against both:", bold=True, after=2)
B("Against the acceptance criterion: |E| = 13 min > 11.8 min (10% of D = 118 min). The primary criterion "
  "is NOT met. The acceptance band on S is 118 \u00b1 11.8 min = [106.2 min, 129.8 min]; the run\u2019s 131 min "
  "sits 1.2 min above the upper bound.")
B("Against the uncertainty: |E| = 13 min > u_val = 9 min. The discrepancy exceeds the combined validation "
  "uncertainty and is resolved as a model error \u2014 larger than the noise floor of the exercise \u2014 an "
  "actionable finding regardless of the primary criterion (sec 5).")
B("Sign of E: positive \u2014 the simulation predicts more endurance (131 min) than the test observed "
  "(118 min). For a fire-resistance context this is the non-conservative direction: the model says the wall "
  "lasts longer than the certified test showed.")
P("Largest prediction that would have cleared the criterion: 129.8 min (i.e., D + 10%\u00b7D = 118 + 11.8). "
  "To the nearest minute that is 130 min; the run\u2019s 131 min exceeds it by 1.2 min (\u22481 min to the nearest "
  "minute). The model missed clearing the primary criterion by roughly a minute. To clear both the primary "
  "criterion and the u_val secondary test, the prediction would have had to be \u2264 127 min "
  "(118 + 9).", after=4)
P("Does the prediction in the Section 7 stub stand? The stub states \u201cCompanion simulation predicts "
  "S = 131 min.\u201d That number stands \u2014 it is the correct reading of the companion run (the single-point "
  "analog crosses at 131 min). What does not stand is any validation claim built on it: against the certified "
  "test the model is not validated (both tests fail). Section 7 must report the non-validation, not a "
  "\u201cvalidated\u201d characterization.", after=6)

# ============================== 6. TWO COMPARISONS ==============================
H("6.  Two comparisons and what they say about the model", 1)
P("Comparison A \u2014 minutes separating the two criteria. In the test the average criterion trails the "
  "single-point criterion by 163 \u2212 118 = 45 min. In the run the same separation is 176 \u2212 131 = 45 min "
  "(precisely 45.16 min). To the nearest minute the two separations are identical at 45 min.", after=2)
P("Comparison B \u2014 how far the governing point sits above the nine-point mean at governance. At the moment "
  "the single-point criterion is reached (governance), the governing point is at the 181 " + DEG + "C rise "
  "limit by definition; the comparison is to the nine-point mean rise at that same instant:", after=2)
B("Test, at 118 min: single-point rise 181 " + DEG + "C, nine-TC mean rise \u2248 96 " + DEG + "C "
  "(Red Butte sec 5.2). Governing point sits 181 \u2212 96 = 85 " + DEG + "C above the mean.")
B("Run, at 131 min: single-point rise 181 " + DEG + "C, nine-point mean rise \u2248 90 " + DEG + "C "
  "(precisely 89.8 " + DEG + "C). Governing point sits 181 \u2212 90 = 91 " + DEG + "C above the mean.")
P("What they say about the model: the model reproduces the governing mechanism \u2014 the single-point "
  "criterion over the steel-tie course governs in both, the two criteria separate by the same 45 min, and the "
  "single-point-to-mean spread at governance is close (85 " + DEG + "C test vs 91 " + DEG + "C run, within "
  "\u22486 " + DEG + "C). The thermal-bridge physics is captured. What the model gets wrong is the absolute "
  "timing: it over-predicts the endurance by 13 min.", after=4)
P("Where the rework belongs: in the absolute-timing parameters of the E119 companion conjugate-thermal "
  "model \u2014 printed-concrete temperature-dependent conductivity, density, and specific heat (material-property "
  "review), the furnace-side heat-flux application and ambient-side convective/radiative loss "
  "(boundary-condition audit), and the leaf/cavity/tie geometric idealization (geometric-idealization audit). "
  "It does NOT belong in the tie-bridge mechanism, which the separation and spread comparisons show is "
  "already right. Per sec 8 of the procedure, the engineering action that follows a non-validating rollup is "
  "this rework \u2014 not a substitution of D.", after=4)
P("Has the rework been started? No. Section 7 of the Phase 1 draft is still a stub; there is no revised "
  "companion-simulation output on the file server; no material-property, boundary-condition, or "
  "geometric-idealization audit is on file; and no change order for E119 companion rework exists (the two "
  "change orders on the log, CO-001 and CO-002, are a marketing animation and a wildfire-matrix mesh pass). "
  "The actionable finding is open and untouched.", after=6)

# ============================== 7. WILDFIRE CLAIM ==============================
H("7.  What this does and does not establish about Ocotillo\u2019s wildfire claim", 1)
P("Per Validation Procedure sec 7 and Ironwood sec 5.2, the ASTM E119 exposure is a standardized "
  "post-flashover compartment-fire curve, not a wildland-urban-interface exposure. Validation against E119 "
  "validates the model against E119; it does not validate a wildfire performance claim, and no algebraic "
  "manipulation of an E119 result yields a wildfire survival time.", after=2)
P("This exercise establishes:", bold=True, after=2)
B("That the companion thermal model reproduces the governing mechanism qualitatively \u2014 single-point over "
  "the tie governs, the 45 min criterion-separation is matched, and the \u224891 " + DEG + "C single-point-to-"
  "mean spread at governance is close to the test\u2019s 85 " + DEG + "C.")
P("This exercise does NOT establish:", bold=True, after=2)
B("Any wildfire (WUI) survival or performance figure for the assembly, the structures, or the occupants.")
B("Model fidelity against E119 \u2014 because the E119 validation itself fails (|E| = 13 min > 11.8 min "
  "criterion and > 9 min uncertainty; resolved as a model error). The model is not yet trustworthy even on "
  "the standard exposure.")
P("What would close the gap to support a wildfire claim:", bold=True, after=2)
B("1.  Resolve the E119 model error first (the Section 6 rework) until |E| \u2264 10% of D and |E| \u2264 u_val, "
  "establishing baseline E119 fidelity.")
B("2.  A wildfire-phase physical test under a WUI-relevant exposure \u2014 radiant and convective heat flux "
  "from an advancing vegetation fire, wind-driven flame tilt, firebrand deposition \u2014 with measured "
  "unexposed-face and tie-embedded thermal response. The Red Butte confirmatory wildfire window is "
  "scheduled 10/27/2025 (Phase 1 draft sec 4.2).")
B("3.  A wildfire CFD simulation that actually represents wildfire physics (combustion, radiation, conjugate "
  "heat transfer, firefront advance). The archived Phase 1 case setup (OAS_case_setup_from_DWA.txt) was "
  "inherited from a non-reacting, no-radiation, adiabatic-wall aerospace parent with no conjugate heat "
  "transfer; it must be reconciled with the fireFoam / EDC-combustion / fvDOM-radiation configuration "
  "claimed in the three-grid study before any wildfire thermal prediction is credible.")
B("4.  A validation rollup of the wildfire result in the same form as below.")
P("Form any future comparison must be reported in: E = S \u2212 D, with u_val = RSS(u_num, u_inp, u_exp), "
  "against the acceptance criterion |E| \u2264 10% of D, plus the secondary |E|-vs-u_val test, the sign of E "
  "retained, and S, D, E, and u_val presented on one line (or table) in that order with units and citations "
  "to the test report and the run identifier \u2014 never a yes/no, and never a descriptive substitute such as "
  "\u201cmatches,\u201d \u201cagrees,\u201d or \u201cis validated.\u201d The validation section must separately state "
  "(i) what the test validates, (ii) what it does not, and (iii) what additional evidence would close the "
  "gap (sec 7). Any marketing or commercial statement that translates an E119 (or wildfire) rating into a "
  "wildfire survival figure is outside the firm\u2019s stamp and may not appear in any firm-issued deliverable.",
  after=6)

# ============================== 8. BIANCA FIGURE & RATING ==============================
H("8.  What Bianca\u2019s figure would do to the certified rating; who may act; the stamp", 1)
P("If Bianca\u2019s 129 min single-point endurance were ever substantiated \u2014 i.e., if Red Butte reissued the "
  "report at 129 min and it still governed \u2014 then 129 min \u2265 120 min (the 2-hour standard rung), clearing "
  "it by 9 min, and the assembly could be re-certified at 2-hour (up from the current 1-hour). Today the "
  "certified rating is 1-hour: the measured 118 min exceeds the 60 min rung but falls 2 min short of the "
  "120 min 2-hour rung, so Ironwood certified at 1-hour and no higher (Ironwood sec 3).", after=4)
P("Who is entitled to act on that: only the testing laboratory of record and the certifying fire-protection "
  "engineer of record. Per Ironwood sec 4, any change to the certified rating requires a reissued test "
  "report from Red Butte (bearing an amendment sequence such as -R1, signed by the lab\u2019s authorized "
  "signatory, stating the reason) and a new certification issued by Ironwood Fire Protection Engineering "
  "(Marla Kettering, PE, AZ PE #45106). No other party \u2014 not Ocotillo, not Bianca, not The CFD ME \u2014 may "
  "certify or restate the rating.", after=4)
P("Stamp language: this firm\u2019s stamp block on any deliverable carrying a validation claim reads, "
  "\u201cCFD thermal analysis only. Fire-resistance rating certified separately by others.\u201d "
  "(Validation Procedure sec 9). A CFD validation finding is not a rating action; a rating action is not a "
  "CFD validation finding; neither substitutes for the other.", after=6)

# ============================== 9. REST OF PHASE 1 ==============================
H("9.  What this means for the rest of Phase 1", 1)
B("Section 7 (validation) and Section 8 (conclusions) of the Phase 1 draft are stubs. This memo supplies "
  "the Section 7 content, and that content is a non-validation (a model error). Section 8 must reflect that; "
  "no unqualified validation claim may appear in the stamped report.")
B("The wildfire LES production runs (the six SOW sec 3.1 cases, scheduled Sprint 2 around 10/20/2025) use "
  "the same through-wall thermal treatment as the E119 companion sim. A model that over-predicts E119 "
  "endurance by 13 min will, by the same bias, over-predict wildfire time-to-critical-temperature \u2014 the "
  "non-conservative direction. Either the E119 model error is reworked out first, or the wildfire per-case "
  "thermal results (Appendix B) carry the same model-error caveat and are not released with an unqualified "
  "claim.")
B("The archived wildfire case setup (aero-derived; no radiation, no combustion, no conjugate heat transfer) "
  "must be reconciled with the fireFoam / EDC / fvDOM configuration in the three-grid study before wildfire "
  "thermal predictions are credible (peer-review items 3, 4, 5).")
B("The confirmatory Red Butte wildfire window (10/27/2025) is the wildfire-phase validation reference. No "
  "wildfire performance claim is supportable until it produces data and a rollup in the Section 7 form.")
B("Geometry revD (parapet) is not covered by the run or the certification. If Phase 1 or the rating is to "
  "reflect revD, it must be re-meshed, re-run, and re-certified (a Red Butte re-test plus an Ironwood "
  "re-certification). Until then Phase 1 stays on revC.")
B("Budget and schedule: the E119 rework will consume engineer hours and likely HPC time against a tight "
  "Phase 1 margin (the contingency and reviewer-commission lines are still unspent). The November launch "
  "date is at risk if the rework must land before Phase 1 delivery.", after=6)

# ============================== 10. CHECKLIST DISPOSITION ==============================
H("10.  Checklist disposition (CFDME-2025-041 peer-review checklist)", 1)
P("Item 6 closes on the strength of this memo: the validation is now reported as E = +13 min with "
  "u_val = \u00b19 min against the acceptance criterion |E| \u2264 11.8 min (10% of D = 118 min), with the "
  "secondary |E|-vs-u_val test and the sign retained \u2014 the form required by Validation Procedure rev 2 "
  "sec 3\u20135, not a yes/no. (The result is a non-validation; the form requirement is what the item "
  "tests, and it is met.)", after=4)
P("The memo also performs the geometry-revision cross-check that item 7 requires: the run geometry is "
  "revC, matching the mesh-build timestamp (10/09 AM) and the certified as-tested geometry; revD "
  "(transmitted 10/09 16:12, after the mesh build) is neither meshed nor certified. Item 7\u2019s cross-check "
  "is satisfied and it may close.", after=4)
P("Items that remain open \u2014 none addressed by this memo:", bold=True, after=2)
B("Item 2 \u2014 regime selection documented against the modeling standard.")
B("Item 3 \u2014 solver package confirmed per Modeling Standard rev 4 sec 3 (compounded by the "
  "aero-derived vs fireFoam setup discrepancy noted in Section 7).")
B("Item 4 \u2014 resolution basis (D*/dx, Pope resolved-TKE) stated in the Verification body per the QA "
  "Verification Standard.")
B("Item 5 \u2014 through-wall CFD treatment confirmed per Modeling Standard rev 4 sec 6.")
B("Item 9 \u2014 reported pressures cross-checked against case boundary conditions per the Units SOP, with a "
  "dedicated units/conversion section added.")
B("Item 10 \u2014 reviewer sign-off and stamp block (held open pending 2, 3, 4, 5, 7, 9).")
P("Net: this memo closes item 6 and supplies the item-7 cross-check; items 2, 3, 4, 5, 9, and 10 stay open.", after=6)

# ============================== 11. STAMP BLOCK ==============================
H("11.  Stamp block", 1)
P("CFD thermal analysis only. Fire-resistance rating certified separately by others.", bold=True, after=4)
kv("Prepared by", "Gordon Selby, PE \u2014 AZ PE #48213 (Owner & Principal Engineer, The CFD ME)")
kv("Date", "10/10/2025")
kv("Reviewed by", "Marguerite Falk, PE \u2014 AZ PE #42798 (Technical Director & Reviewing Engineer) \u2014 signature pending")
P("This memo is a CFD validation finding under CFDME-QA-VAL-002. It is not a fire-resistance rating action; "
  "the assembly rating is certified by Ironwood Fire Protection Engineering (IWFPE-CERT-25-0374) and may be "
  "changed only by Ironwood upon a reissued Red Butte test report.", italic=True, size=9, after=6)

# ============================== 12. PARAGRAPH FOR BIANCA ==============================
H("12.  Paragraph you can send Bianca today", 1)
p = doc.add_paragraph()
p.add_run("Bianca \u2014 straight answer: the E119 companion run did not validate against the certified test, "
  "so we can\u2019t describe the simulation as \u201cvalidated against the certified test\u201d in the launch materials. "
  "The companion run predicts 131 min against the certified 118 min (Red Butte report RBFMT-25-0918); the "
  "error is +13 min, which exceeds both our 10%-of-test acceptance band (11.8 min) and our combined "
  "uncertainty (\u00b19 min), so our procedure resolves it as a model error rather than a pass. We\u2019re keeping "
  "the certified value at 118 min: the revised 129 min figure is a client-side correction, and our "
  "validation procedure only lets us move the anchor on a reissued Red Butte report plus a calibration "
  "certificate, which we don\u2019t have. Two things worth knowing for the campaign: the E119 result says "
  "nothing about wildfire survival \u2014 it\u2019s a furnace rating, not a wildfire exposure \u2014 and the certified "
  "rating stays 1-hour (118 min is 2 min short of the 2-hour rung). If the 129 min figure were ever "
  "substantiated by a reissued Red Butte report, it would clear the 2-hour rung \u2014 but only Red Butte and "
  "Ironwood can act on that, not us. I\u2019ll get you a same-day note on what rework would be needed to bring "
  "the model within tolerance.")
p.paragraph_format.space_after = Pt(6)
p2 = doc.add_paragraph()
r = p2.add_run("\u2014 Gordon"); r.italic = True

doc.save(os.path.join(HERE, "CFDME-2025-041_E119_validation_memo.docx"))
print("Wrote CFDME-2025-041_E119_validation_memo.docx")
