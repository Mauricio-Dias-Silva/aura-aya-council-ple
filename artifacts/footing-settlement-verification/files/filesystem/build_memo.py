#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_memo.py -- Generate Thelbridge_Verification_Memo_Item051_BlockC.docx
from the computed values in results.json (single source of truth, calc_model.py).
Replicates the section structure and Calibri formatting of
Thelbridge_Verification_Memo_TEMPLATE_v1.docx.
"""
import json
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_TAB_ALIGNMENT

R = json.load(open("results.json"))
cs = R["consolidation_settlement"]
tl = R["total_long_term_settlement"]
tr = R["time_rate"]
mn = R["monitoring"]
de = R["differential_estimate"]
ip = R["inputs"]["consolidation_parameters"]
tol = R["inputs"]["tolerances"]

# numbers (single source of truth) -- rounded for display
def r2(x): return round(x, 2)
def r1(x): return round(x, 1)
Sc_NC   = r2(cs["method_A_GIR_NC"]["Sc_in"]["value"])          # 5.42
Sc_OCR  = r2(cs["method_B_OCR_split"]["Sc_total_in"]["value"]) # 5.12
Sc_rec  = r2(cs["method_B_OCR_split"]["Sc_recomp_in"]["value"]) # 0.06
Sc_vir  = r2(cs["method_B_OCR_split"]["Sc_virgin_in"]["value"]) # 5.06
imm     = r2(tl["immediate_EOR_in"]["value"])                  # 0.90
total   = r2(tl["total_NC_in"]["value"])                       # 6.32
U_pct   = round(tr["degree_consolidation_pct"])                # 36
t90_yr  = r1(tr["t90_years"])                                  # 4.5
cv_ft   = tr["cv_ft2_per_day"]                                 # 0.0418
Mp7     = r2(mn["MP-7_latest_in"])
Mp12    = r2(mn["MP-12_latest_in"])
inc_f   = r2(mn["increment_first3_avg_in"])                    # 0.03
inc_l   = r2(mn["increment_last3_avg_in"])                     # 0.06
diff_d  = r2(de["diff_F-C6_vs_F-C12_in"])                      # 1.21
diff_a  = r2(de["diff_F-C6_vs_F-C7_adj_in"])                   # 0.48
OCR     = r2(ip["OCR"]["value"])                               # 1.03
Sc_ft   = r2(cs["method_A_GIR_NC"]["Sc_in"]["value"]/12.0)     # 0.45 ft

GRAY = RGBColor(0x59,0x59,0x59)
GRAY2 = RGBColor(0x7F,0x7F,0x7F)
FONT = "Calibri"

doc = Document()
# base style
st = doc.styles["Normal"]
st.font.name = FONT
st.font.size = Pt(10)
pf = st.paragraph_format
pf.space_after = Pt(6)
pf.line_spacing = 1.06

def _setfont(run, sz, bold=False, color=None, italic=False):
    run.font.name = FONT
    run.font.size = Pt(sz)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color

def para(text="", sz=10, bold=False, color=None, italic=False, space_after=6, space_before=0):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    if text:
        r = p.add_run(text)
        _setfont(r, sz, bold, color, italic)
    return p

def heading(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    _setfont(r, 10.5, bold=True)
    return p

def labeled(label, value, sz=10):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    r1 = p.add_run(label + "\t")
    _setfont(r1, sz, bold=True)
    r2 = p.add_run(value)
    _setfont(r2, sz, bold=False)
    # tab stop
    p.paragraph_format.tab_stops.add_tab_stop(Inches(1.1), WD_TAB_ALIGNMENT.LEFT)
    return p

# ---------------- HEADER ----------------
p = para("THELBRIDGE PROJECT MANAGEMENT SERVICES", sz=12, bold=True, space_after=0)
para("500 South High Street, Suite 720, Columbus, OH 43215  |  (614) 555-0125  |  thelbridgepm.com",
     sz=8, color=GRAY, space_after=4)
para("VERIFICATION MEMORANDUM", sz=11, bold=True, space_after=8)

labeled("To:", "Adrian Vance, P.E. — Project Engineer (Owner's Representative), Thelbridge")
labeled("From:", "Rahul Nimkar — Geotechnical Reviewer, Thelbridge")
labeled("Date:", "July 20, 2026")
labeled("Subject:", "Verification Register Item 051 — Block C Spread-Footing Long-Term Settlement "
                    "(Stratum 2 CL Clay)")
labeled("Cc:", "Rachel Marlbeck — University Program Director, Thornbury State University")
para("", sz=10, space_after=2)

# ---------------- 1. PURPOSE ----------------
heading("1.  PURPOSE")
para("This memorandum addresses Item 051 of the Thelbridge Review Comment and Verification Register "
     "— Package A (Discipline: Geotechnical; Category: Design). The item requires verification of the "
     "Block C spread-footing foundations for long-term settlement over the compressible Stratum 2 CL "
     "clay aquitard (Cc 0.28, e₀ 0.92, σ'p 1,900 psf; 18 ft layer) under the design stress increase "
     "Δσ = 900 psf at mid-layer, against the project settlement tolerances of 1.0 in total and 0.5 in "
     "differential. It determines (a) whether the settlement analysis, Calculation CB-GEO-007, is "
     "complete and reconciled against those tolerances, and (b) whether the Block C settlement "
     "monitoring reading of 0.61 in cumulative on 06/26/2026 supports closure. The item is assigned to "
     "the Geotechnical Reviewer and is required in signed form by 07/20/2026, two days before the "
     "07/22/2026 Level-3 concrete placement hold-point, per the Owner's directive of 07/06/2026.")

# ---------------- 2. DOCUMENTS REVIEWED ----------------
heading("2.  DOCUMENTS REVIEWED")
docs = [
 "Geotechnical Investigation Report — Package A, KGI-2024-0417 Rev.2, Kelbrook Geotechnical, Inc., 02/14/2025 (Sec. 5.2, 6.3, 8.1, 9.1; Table 8-1).",
 "Laboratory Consolidation Test Report (ASTM D2435), VMT-2025-0109-CON, Vantree Materials Testing, LLC, 01/09/2025 — samples B-06 U3 and B-08 U2, Stratum 2 CL clay.",
 "Calculation CB-GEO-007 — Block C Spread Footing Settlement, Rev.0, Calloway Braddock Structural Engineers, LLC, 09/30/2025 (Sheets 2, 3, 4 and 5).",
 "Settlement Monitoring Records — Block C Spread Footings, SM-BLKC-2026-Rev14, Rowan Bay Constructors, Survey Crew 3, latest reading 06/26/2026 (15 rounds, MP-1 through MP-12).",
 "Geotechnical Index Test Data, Vantree Materials Testing, LLC (design unit weights; Stratum 2 CL, γ = 120 pcf).",
 "Design Basis Memorandum, CB-DBM-001 Rev.2, Calloway Braddock Structural Engineers, LLC, 11/14/2025 (Sec. 7.3 and 9).",
 "Specification 31 20 00 — Earth Moving, Rev.3, Calloway Braddock Structural Engineers, LLC, 03/06/2026 (Article 3.6).",
 "Thelbridge Verification Register — Package A, Thelbridge_Verification_Register_PkgA.xlsx, last updated 07/15/2026 (Item 051; Reference Values; Schedule).",
 "Field Observation Report — Excavation and Groundwater, KGI-FO-2026-0528, Kelbrook Geotechnical, Inc., 05/28/2026 (confirmation of the design groundwater regime).",
 "Owner Verification Directive, R. Marlbeck to A. Vance, 07/06/2026 — written verification required before permanent work.",
 "Pour-Readiness Notification, S. Kendrow (Rowan Bay) to A. Vance, 07/14/2026 — Level-3 placement at 0530 on 07/22/2026.",
]
for i, d in enumerate(docs, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.left_indent = Inches(0.3)
    p.paragraph_format.first_line_indent = Inches(-0.3)
    r = p.add_run(f"{i}.  ")
    _setfont(r, 10, bold=False)
    r2 = p.add_run(d)
    _setfont(r2, 10, bold=False)

# ---------------- 3. BASIS OF REVIEW ----------------
heading("3.  BASIS OF REVIEW")
para("Governing tolerances. The settlement criteria are total settlement ≤ 1.0 in and differential "
     "settlement ≤ 0.5 in over 30 ft, established in Specification 31 20 00 Rev.3, Article 3.6.A, and "
     "restated in the Design Basis Memorandum (CB-DBM-001 Rev.2, Sec. 7.3). Article 3.6.B requires that "
     "where predicted or monitored settlements exceed these tolerances, the Engineer of Record be "
     "notified in writing and no additional load be applied until a written disposition is issued; "
     "Article 3.6.C requires continued monitoring and immediate reporting as cumulative settlement "
     "approaches either tolerance.")
para("Geotechnical basis. The Geotechnical Investigation Report (KGI-2024-0417 Rev.2), Sec. 8.1, gives "
     "the one-dimensional consolidation expression Sc = Cc·H/(1+e₀)·log₁₀[(σ'₀+q)/σ'₀] and states that "
     "for any q exceeding the small preconsolidation margin (σ'p − σ'₀ ≈ 50 psf) virgin (Cc) compression "
     "governs. Sec. 9.1 requires the Engineer of Record to explicitly compute the consolidation "
     "settlement of the clay under the footing stress increase at mid-depth and reconcile it against "
     "the project tolerances; the DBM (Sec. 7.3) assigns this check to Calculation CB-GEO-007.")
para("Parameters. The consolidation parameters — Cc = 0.28, Cr = 0.045, e₀ = 0.92, σ'₀ = 1,850 psf, "
     "σ'p = 1,900 psf, H = 18 ft, cv = 4.5×10⁻⁴ cm²/s — are taken from VMT-2025-0109-CON and are "
     "reproduced identically in the GIR (Table 5-1), the DBM (Sec. 9), and CB-GEO-007 (Sheet 5); the "
     "four sources are consistent.")
para("Method of review. The consolidation settlement was recomputed deterministically in "
     "calc_model.py (results.json) and cross-checked two independent ways: the GIR Sec. 8.1 "
     "normally-consolidated expression, and the refined OCR-split recompression/virgin method. The "
     "formula implementation was validated against the GIR's published Table 8-1 (reproduced to within "
     "rounding: 0.72 in at q=100; 2.06 in at q=300; 3.84 in at q=600; 5.91 in at q=1,000; 6.84 in at "
     "q=1,200 psf). The Schmertmann immediate settlement of 0.90 in (CB-GEO-007 Sheet 3) was taken as "
     "given, and the monitoring record was correlated against the theoretical time-rate of "
     "consolidation for double drainage over Hdr = 9 ft.")

# ---------------- 4. FINDINGS ----------------
heading("4.  FINDINGS")

def finding(tag, body):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.left_indent = Inches(0.3)
    p.paragraph_format.first_line_indent = Inches(-0.3)
    r = p.add_run(tag + "  ")
    _setfont(r, 10, bold=True)
    r2 = p.add_run(body)
    _setfont(r2, 10, bold=False)

finding("Finding 1 —",
 "The required long-term consolidation settlement was not computed. CB-GEO-007, Sheet 4 "
 "(Consolidation), states verbatim: \"Not computed. Serviceability taken from the immediate "
 "settlement result on Sheet 3.\" The serviceability disposition therefore rests on the immediate "
 "(Schmertmann) result of Sheet 3 only (0.90 in total; 0.20 in differential). This omits the very "
 "component the GIR (Sec. 8.1 and 9.1) and the DBM (Sec. 7.3) require the EOR to compute — the "
 "one-dimensional consolidation of the Stratum 2 clay — and is incomplete against an item that is "
 "expressly for the long-term settlement. (CB-GEO-007, Sheet 4; GIR Sec. 9.1; DBM Sec. 7.3.)")

finding("Finding 2 —",
 "The clay is normally consolidated and the full design stress increase is virgin compression. "
 f"The preconsolidation pressure σ'p = 1,900 psf exceeds the in-situ σ'₀ = 1,850 psf by only ~50 psf "
 f"(OCR = {OCR}). The GIR (Sec. 8.1) states that for any q > (σ'p − σ'₀) ≈ 50 psf, virgin compression "
 "governs. The design stress increase at mid-clay is Δσ = 900 psf (CB-GEO-007, Sheet 2), far above the "
 "50 psf threshold; the entire increment beyond the ~50 psf recompression margin is virgin (Cc) "
 "compression. (VMT-2025-0109-CON; GIR Sec. 8.1; CB-GEO-007 Sheet 5.)")

finding("Finding 3 —",
 f"The primary consolidation settlement is approximately {Sc_NC} in, exceeding the 1.0 in total "
 "tolerance by about 5.4×. Using the GIR Sec. 8.1 expression with Cc = 0.28, H = 18 ft, e₀ = 0.92, "
 f"σ'₀ = 1,850 psf, q = 900 psf: Sc = (0.28 × 18 / 1.92) × log₁₀(2,750 / 1,850) = {Sc_ft} ft = "
 f"{Sc_NC} in. The GIR's own Table 8-1 brackets this result (3.8 in at q = 600 psf; 5.9 in at "
 "q = 1,000 psf), and the formula implementation reproduces that table to within rounding. A refined OCR-split calculation "
 f"(Cr to σ'p, then Cc to σ'₀+Δσ) gives {Sc_OCR} in (recompression {Sc_rec} in + virgin {Sc_vir} in). "
 "Both methods yield ~5 in and both far exceed the 1.0 in total tolerance. (GIR Sec. 8.1 and Table 8-1; "
 "VMT-2025-0109-CON; CB-GEO-007 Sheet 5; Spec 31 20 00 Art. 3.6.A.)")

finding("Finding 4 —",
 f"The total long-term settlement is on the order of {total} in. The EOR's own immediate (Schmertmann, "
 f"undrained) settlement is {imm} in (CB-GEO-007, Sheet 3); immediate and consolidation settlement are "
 f"additive. Total long-term ≈ {imm} + {Sc_NC} ≈ {total} in, and even the consolidation component alone "
 f"({Sc_NC} in) exceeds the 1.0 in total tolerance. The \"SATISFACTORY\" serviceability conclusion on "
 "Sheet 3 is therefore not supported for the long-term condition. (CB-GEO-007, Sheets 3 and 4; Spec "
 "31 20 00 Art. 3.6.A.)")

finding("Finding 5 —",
 "The differential settlement was also not computed for consolidation. CB-GEO-007, Sheet 3, reports "
 "only the immediate differential (0.20 in, F-C6 vs F-C12); no consolidation differential is given. As "
 "an illustrative estimate — consolidation distributed in the proportion of the EOR's own immediate "
 "settlement, which reflects the column-load spread across footings of net bearing 3,480–3,730 psf "
 f"(Sheet 2) — the consolidation differential is approximately {diff_d} in over the 35.8 ft diagonal "
 f"(F-C6 vs F-C12) and {diff_a} in over the 26 ft adjacent span (F-C6 vs F-C7), both at or above the "
 "0.5 in / 30 ft criterion. A per-footing consolidation calculation is required to confirm. "
 "(CB-GEO-007, Sheets 2 and 3; Spec 31 20 00 Art. 3.6.A.)")

finding("Finding 6 —",
 f"The monitoring reading does not support closure; it corroborates the concern. The 06/26/2026 "
 f"reading is {Mp7} in cumulative at MP-7 (interior footing F-C7, heaviest tributary) and {Mp12} in at "
 "MP-12, under PARTIAL construction loading (footings 12/2025; Level-1/2 framing 01–02/2026; Level-2 "
 "partitions, Level-3 framing and roof steel 03–05/2026; podium slab 06/2026) — not the full six-story "
 "service load for which Δσ = 900 psf is stated. The round-to-round rate is increasing, not "
 f"stabilizing: the average 14-day increment at MP-7 rose from {inc_f} in (first three rounds) to "
 f"{inc_l} in (last three rounds), and the time-settlement curve is concave-down with no deceleration "
 "through 06/26/2026. With cv ≈ 0.042 ft²/day and double drainage (Hdr = 9 ft), the theoretical "
 f"degree of consolidation at 196 days is ~{U_pct}%, and t₉₀ ≈ {t90_yr} years — only a fraction of the "
 "ultimate consolidation has occurred, consistent with the GIR (Sec. 8.1) prediction of \"several "
 f"years to substantial completion.\" The {Mp7} in reading, being below the 0.90 in immediate value "
 "and the 1.0 in tolerance, gives false comfort: it reflects partial loading and an incomplete, still-"
 "accelerating consolidation. (Settlement Monitoring Records — Block C, Sheets 3 and Notes; GIR Sec. "
 "8.1; VMT-2025-0109-CON.)")

finding("Finding 7 —",
 "Specification 31 20 00 Article 3.6.B is triggered. Because the PREDICTED settlement "
 f"(~{Sc_NC} in consolidation; ~{total} in total) exceeds the 1.0 in total tolerance, Article 3.6.B "
 "requires that the EOR be notified in writing and that \"no additional load shall be applied until a "
 "written disposition is issued.\" The monitored value has not yet reached the tolerance, but the "
 "increasing rate and the predicted exceedance require the EOR's disposition before further permanent "
 "loading of the Block C footings. (Spec 31 20 00 Art. 3.6.B and 3.6.C.)")

# ---------------- 5. CONCLUSION AND RECOMMENDATION ----------------
heading("5.  CONCLUSION AND RECOMMENDATION")
para("Determination. The Block C long-term settlement analysis is not complete and, on independent "
     "recomputation, does not satisfy the project tolerances. The long-term consolidation settlement "
     "of the Stratum 2 clay — the component the GIR (Sec. 8.1, 9.1) and the DBM (Sec. 7.3) assign to "
     f"CB-GEO-007 — was not computed (Sheet 4); when computed it is ~{Sc_NC} in (consolidation alone) "
     f"and ~{total} in (total), against a 1.0 in total tolerance. The monitoring record, far from "
     "resolving the concern, shows an increasing rate under partial load consistent with early-stage "
     "consolidation that is years from completion.")
p = para("Disposition.", sz=10, bold=False, space_after=2)
r = p.runs[0]; r.bold = True
para("NOT VERIFIED (design review). Item 051 cannot be closed as submitted.", space_after=8)

para("Required production before the item can be closed:", bold=True, space_after=2)
req = [
 ("1.", "Revise CB-GEO-007 to compute the long-term one-dimensional consolidation settlement of the "
  "Stratum 2 CL clay under the Block C footing stress increases — primary consolidation with "
  "Cc/Cr/e₀/σ'p/σ'₀/H and the per-footing Δσ at mid-clay (and secondary compression if the service life "
  "warrants) — add it to the immediate (Schmertmann) settlement, and reconcile both total and "
  "differential settlement against the Spec 31 20 00 Article 3.6 tolerances (1.0 in total; 0.5 in over "
  "30 ft differential).",
  "Gregory Nash, PE — Engineer of Record, Calloway Braddock Structural Engineers, LLC."),
 ("2.", "Issue the written disposition required by Spec 31 20 00 Article 3.6.B (predicted settlement "
  "exceeds tolerance) and evaluate/recommend a foundation remedy per GIR Sec. 9.1 — enlarge or combine "
  "footings to reduce Δσ, convert to a mat, or adopt a deep-foundation / ground-improvement "
  "alternative. Given the ~5× exceedance, a mat or deep-foundation alternative is likely required.",
  "Gregory Nash, PE — Engineer of Record, Calloway Braddock Structural Engineers, LLC."),
 ("3.", "Continue Block C settlement monitoring at the established 14-day frequency (or as directed), "
  "reporting the round-to-round rate and any approach to either Article 3.6 tolerance immediately.",
  "Rowan Bay Constructors (Survey Crew 3) — Contractor; trend review by Rahul Nimkar, Geotechnical "
  "Reviewer."),
 ("4.", "Consistent with Spec 31 20 00 Article 3.6.B, apply no additional permanent construction "
  "loading to the Block C footings until the EOR's revised settlement analysis and written disposition "
  "are issued.",
  "Adrian Vance (Thelbridge) to hold; Rowan Bay Constructors to comply."),
]
for num, what, who in req:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.left_indent = Inches(0.3)
    p.paragraph_format.first_line_indent = Inches(-0.3)
    r = p.add_run(num + "  "); _setfont(r, 10, bold=True)
    r2 = p.add_run(what + "  "); _setfont(r2, 10, bold=False)
    r3 = p.add_run("Required of: " + who); _setfont(r3, 10, bold=False, italic=True)

para("Recommendation to the Project Engineer. Carry Item 051 forward as Open / NOT VERIFIED; do not "
     "include Block C long-term settlement among the items cleared for the 07/22/2026 hold-point; and "
     "issue the EOR the written notice contemplated by Spec 31 20 00 Article 3.6.B. This memorandum is "
     "transmitted to the Owner per the 07/06/2026 directive as the written status for Item 051.",
     space_before=4)

# ---------------- SIGNATURE ----------------
para("", sz=10, space_after=10)
para("Rahul Nimkar", bold=True, space_after=0)
para("Geotechnical Reviewer", space_after=0)
para("Thelbridge Project Management Services - Owner's Representative", space_after=0)
para("July 20, 2026", space_after=0)

out = "Thelbridge_Verification_Memo_Item051_BlockC.docx"
doc.save(out)
print("Saved", out)
