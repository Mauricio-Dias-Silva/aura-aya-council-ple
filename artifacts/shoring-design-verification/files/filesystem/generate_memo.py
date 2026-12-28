#!/usr/bin/env python3
"""
generate_memo.py — Generate the Item 048 Verification Memo from the template.
Preserves the template's section structure (1. PURPOSE through 5. CONCLUSION).
"""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from copy import deepcopy
from lxml import etree
import json

# Load results
with open("results.json") as f:
    R = json.load(f)

doc = Document("Thelbridge_Verification_Memo_TEMPLATE_v2.docx")

# ---- Helper: insert a new paragraph AFTER a given paragraph ----
def insert_para_after(ref_para, text="", bold=False, style_para=None):
    """Insert a new paragraph after ref_para and return it."""
    new_p = deepcopy(ref_para._p)
    # Clear the content of the copied paragraph
    for child in list(new_p):
        if child.tag.endswith('}r') or child.tag.endswith('}hyperlink'):
            new_p.remove(child)
    ref_para._p.addnext(new_p)
    from docx.text.paragraph import Paragraph
    new_para = Paragraph(new_p, ref_para._parent)
    if text:
        run = new_para.add_run(text)
        run.bold = bold
        if style_para and style_para.style:
            new_para.style = style_para.style
    return new_para

# ---- Helper: set paragraph text (replacing all runs) ----
def set_para_text(para, text, bold=False):
    for run in para.runs:
        run.text = ""
    if para.runs:
        para.runs[0].text = text
        para.runs[0].bold = bold
    else:
        run = para.add_run(text)
        run.bold = bold

# ---- Helper: add a run to a paragraph ----
def add_run(para, text, bold=False):
    run = para.add_run(text)
    run.bold = bold
    return run

# ============================================================================
# Fill in header fields (To/From/Date/Subject) — paragraphs 3-6
# ============================================================================
paras = doc.paragraphs

# Para 3: To:
set_para_text(paras[3], "To:\tRachel Marlbeck, University Program Director — Thornbury State University")

# Para 4: From:
set_para_text(paras[4], "From:\tAdrian Vance, Project Engineer (Structural/Geotechnical) — Thelbridge Project Management Services")

# Para 5: Date:
set_para_text(paras[5], "Date:\t07/20/2026")

# Para 6: Subject:
set_para_text(paras[6], "Subject:\tVerification of Register Item 048 — Block B Plant-Room Shoring Design "
           "(Submittal 31-SH-B Rev.1 as supplemented by Rev.2, Letter KE-L-2026-0713)")

# ============================================================================
# Section 1: PURPOSE — Para 7 is heading, Para 8 is instruction (replace)
# ============================================================================
set_para_text(paras[8],
    "This memorandum records Thelbridge's verification of Register Item 048 on the Package A "
    "Review Comment and Verification Register. Item 048 requires verification of the Block B "
    "plant-room support-of-excavation (SOE) shoring design — Submittal 31-SH-B, prepared by "
    "Kesterline Engineering, PC (Rev.1 sealed 06/11/2026 by Byron A. Halvard, PE, Ohio "
    "#E-58730) as supplemented by Revision 2 (Letter KE-L-2026-0713, dated 07/13/2026, sealed "
    "by the same engineer) — against the logged site groundwater and subsurface conditions "
    "for Package A. The item falls due on 07/20/2026 and gates the Contractor's planned "
    "08/10/2026 start of the Block B plant-room excavation. The determination set out below "
    "establishes which of the design's checks can be carried forward as they stand and which "
    "cannot, what the excavation this item releases would do to the permanent work already "
    "built at Block B, what has to be produced before the excavation can start and who has "
    "to produce it, and what the disposition means for the 08/10/2026 start date.")

# ============================================================================
# Section 2: DOCUMENTS REVIEWED — Para 10 is heading, Para 11 is instruction
# ============================================================================
set_para_text(paras[11],
    "The following documents were reviewed for this verification:")

docs = [
    "Submittal 31-SH-B Rev.1 — Block B Plant-Room Shoring Calculations, Kesterline Engineering, PC, sealed 06/11/2026 by B.A. Halvard, PE (Ohio #E-58730).",
    "Kesterline Revision 2 Engineering Supplement to Submittal 31-SH-B, Letter Reference KE-L-2026-0713, dated 07/13/2026, sealed 07/13/2026 by B.A. Halvard, PE. Supersedes Rev.1 Sections 3.4, 4.3, 5, 6, 7, 9, 10; adds Supplement Sections R2.1–R2.8.",
    "Geotechnical Investigation Report, KGI-2024-0417 Rev.2, Kelbrook Geotechnical, Inc., dated 02/14/2025, sealed by Alden Roscombe, PE (Ohio #E-54118).",
    "Boring Logs and Groundwater Monitoring Record, Borings B-01 through B-09, Kelbrook Geotechnical, compilation through 06/28/2026 (19 monitoring rounds).",
    "Field Observation Report — Excavation and Groundwater, KGI-FO-2026-0528, Kelbrook Geotechnical, dated 05/28/2026.",
    "Design Basis Memorandum, CB-DBM-001 Rev.2, Calloway Braddock Structural Engineers, LLC, dated 11/14/2025, sealed by Gregory Nash, PE (Ohio #E-63421).",
    "Submittal 31-DW-A Rev.1 — Dewatering and Groundwater Control Plan, Rowan Bay Constructors, Inc. / Kesterline Engineering, dated 06/04/2025, sealed by B.A. Halvard, PE.",
    "Sheet S-101 Rev.4 — Foundation Plan, Calloway Braddock Structural Engineers, dated 05/29/2026.",
    "Sheet S-201 Rev.4 — Foundation Sections and Details, Calloway Braddock Structural Engineers, dated 05/29/2026.",
    "Thelbridge Verification Register — Package A, last updated 07/15/2026 (register owner: A. Vance).",
    "Marlbeck Verification Directive, email dated 07/06/2026 (written verification required before permanent work; verifications due 07/20/2026).",
]

ref = paras[11]
for d in docs:
    ref = insert_para_after(ref, "•  " + d)

# ============================================================================
# Section 3: BASIS OF REVIEW — Para 13 is heading, Para 14 is instruction
# ============================================================================
set_para_text(paras[14],
    "The verification was conducted against the logged groundwater and subsurface conditions "
    "as recorded in the project geotechnical record. The governing requirements cited by "
    "number are:")

basis_items = [
    "Geotechnical Investigation Report KGI-2024-0417 Rev.2, Section 7 (groundwater conditions: design water table El. 742.0, confined piezometric head El. 738.0, top of confined aquifer El. 720.0) and Section 9.4 (Block B plant-room excavation: confined-aquifer uplift on the 6-ft clay plug, base-heave mitigation required).",
    "Boring Logs and Groundwater Monitoring Record B-01–B-09: 19 monitoring rounds from 11/22/2024 through 06/28/2026; shallow standpipe range El. 741.6–742.4 (57 readings); deep piezometer range El. 737.7–738.3 (38 readings).",
    "Field Observation Report KGI-FO-2026-0528: confirmation that the two groundwater regimes behaved independently through fill placement, pile driving, and basement excavation, with no departure from the Rev.2 design values.",
    "Design Basis Memorandum CB-DBM-001 Rev.2, Section 6.2: counteracting combinations with 0.9D on the resisting side; minimum factor of safety 1.50 for sliding and base heave.",
    "Submittal 31-DW-A Rev.1, Article 1.2: the dewatering plan is limited to the Block A basement excavation (to subgrade El. 730.0) and does NOT extend to the Block B plant-room excavation; Article 4.1: the confined piezometric head at El. 738.0 is not relieved by the well-point system.",
    "Submittal 31-SH-B Rev.1, as supplemented by Rev.2 (KE-L-2026-0713): the Rev.2 supersession matrix and the Supplement Sections R2.1–R2.8.",
    "Thelbridge register conventions: disposition terms VERIFIED / VERIFIED WITH COMMENT / NOT VERIFIED (design review); Thelbridge does not use the word \"approved.\"",
]

ref = paras[14]
for b in basis_items:
    ref = insert_para_after(ref, "•  " + b)

# ============================================================================
# Section 4: FINDINGS — Para 16 is heading, Para 17 is instruction
# ============================================================================

# We'll build the findings by replacing para 17 with Finding 1 and inserting the rest
findings_ref = paras[17]

findings_content = [
    ("Finding 1 — Groundwater conditions in the Rev.2 supplement match the logged record.",
     [
        "The Rev.2 supplement (R2.1) adopts a design phreatic water table at El. 742.0 behind the wall, a confined piezometric head at El. 738.0 in the deep SW-GW aquifer, and the top of the confined aquifer at El. 720.0. These three values are taken from the Geotechnical Investigation Report KGI-2024-0417 Rev.2 (Section 7) and are confirmed by the full monitoring record. Nineteen (19) monitoring rounds from 11/22/2024 through 06/28/2026 — the most recent reading three weeks before this verification — show the shallow standpipe piezometers (P-01, P-03, P-09) reading in the range El. 741.6 to El. 742.4 (57 individual readings) and the deep piezometers (P-04, P-08, both screened below El. 720.0 within the Block B footprint) reading in the range El. 737.7 to El. 738.3 (38 individual readings). The latest round (06/28/2026) reads El. 742.0–742.2 (shallow) and El. 738.0–738.1 (deep). No monitoring round produced a reading outside the Rev.2 design ranges, and no trend attributable to fill placement, pile installation, or basement excavation is evident in the deep-aquifer piezometers. The Rev.2 groundwater parameters are verified against the logged conditions.",
     ]),
    ("Finding 2 — Base heave check (R2.2) is verified, but is entirely dependent on relief-well depressurization.",
     [
        "The Rev.2 base-heave check evaluates the 6.0-ft clay plug remaining below the excavation subgrade (El. 726.0 to the aquifer top at El. 720.0) against artesian uplift, using the controlled confined head of El. 726.5 maintained by the four relief wells. The working, independently reproduced, is:",
        "   •  Clay plug weight: W = 6.0 ft × 120 pcf = 720 psf",
        "   •  Factored resisting weight (0.9W per DBM §6.2): 0.9 × 720 = 648 psf",
        "   •  Controlled upward water pressure: u = (726.5 − 720.0) × 62.4 pcf = 6.5 × 62.4 = 405.6 psf",
        "   •  Factor of safety: FS = 0.9W / u = 648 / 405.6 = 1.60 ≥ 1.50 required (DBM §6.2) — OK",
        "The independent calculation reproduces the Rev.2 result of FS = 1.60 exactly. The check is adequate — but only at the controlled head. If the relief wells are not operating, the confined head reverts to the logged El. 738.0, the upward pressure becomes u = (738.0 − 720.0) × 62.4 = 18.0 × 62.4 = 1,123.2 psf, and the factor of safety drops to FS = 648 / 1,123.2 = 0.58 — well below 1.50. The base-heave stability of this excavation is therefore entirely dependent on the active relief-well system. This is a design-critical dependency, not a calculation error, but it means the relief wells are not merely a construction convenience: they are a structural element of the shoring design, and their installation, testing, and continuous operation are preconditions for excavation. The 72-hour piezometer confirmation hold required by R2.1 is the verification of this dependency.",
     ]),
    ("Finding 3 — Layered effective-stress and hydrostatic loading (R2.3) is verified.",
     [
        "The Rev.2 replaces the Rev.1 blended-profile dry lateral loading with a layered effective-stress analysis (Ka = 0.307 for the SP-SM fill above El. 738.0; Ka = 0.390 for the CL clay below El. 738.0) combined with full hydrostatic water pressure below the design water table at El. 742.0. The independently computed loading, integrating the effective-stress active earth pressure (with buoyant unit weights γ′ = 55.6 pcf for the fill and 57.6 pcf for the clay below the water table) and adding the triangular hydrostatic water load from El. 742.0 to El. 726.0, yields:",
        "   •  Soil + surcharge component: P_soil = 11,623 lb/ft (Rev.2: 11,622.8 lb/ft) — agreement 0.00%",
        "   •  Hydrostatic water component: P_w = ½ × 62.4 × 16.0² = 7,987.2 lb/ft (Rev.2: 7,987.2) — exact",
        "   •  Total horizontal driving load: 19,610 lb/ft (Rev.2: 19,610) — agreement 0.00%",
        "   •  Total driving moment about the anchor at El. 745.5: 237,275 ft-lb/ft (Rev.2: 237,293) — agreement 0.01%",
        "   •  Total vertical overburden at subgrade: σ_v0 = 250 + (12 × 118) + (12 × 120) = 3,106 psf (Rev.2: 3,106) — exact",
        "The Rev.2 loading is verified. The addition of hydrostatic water pressure (7,987 lb/ft, contributing 113,152 ft-lb/ft of driving moment — 48% of the total) is the principal difference from the Rev.1 dry loading (17,844 lb/ft), and it is this difference that drives the deeper toe, the redesigned anchors, and the re-checked bending and deflection in R2.4 through R2.7.",
     ]),
    ("Finding 4 — Sheet-pile toe embedment (R2.4) is verified.",
     [
        "The Rev.2 lowers the sheet-pile tip from El. 722.0 (Rev.1, 4.0 ft embedment) to El. 719.5 (6.5 ft embedment), extending the toe 0.5 ft into the SW-GW aquifer below the base of the clay. The embedment is checked in the undrained condition using the net passive pressure formulation (pn = 4s_u − σ_v0). The working, independently reproduced, is:",
        "   •  Net passive resistance: p_n = 4(1,400 psf) − 3,106 psf = 5,600 − 3,106 = 2,494 psf",
        "   •  Unfactored passive toe force: P_p = 2,494 × 6.5 = 16,211 lb/ft (Rev.2: 16,211) — exact",
        "   •  Resisting moment about anchor: M_R = 16,211 × 22.75 = 368,800 ft-lb/ft (Rev.2: 368,800) — exact",
        "   •  Rotational factor of safety: FS = 368,800 / 237,293 = 1.55 ≥ 1.50 required — OK",
        "The independent calculation reproduces the Rev.2 FS of 1.55. The 0.5 ft penetration into the SW-GW aquifer is acknowledged in R2.4: the sheet pile is not credited as a cutoff (the aquifer is controlled by the relief wells), and the interlocks are sealed over the aquitard interval per Geotechnical Report Section 9.6. The use of the CL clay undrained shear strength (s_u = 1,400 psf) over the full embedment depth, including the 0.5 ft in the aquifer, is conservative — the dense SW-GW would provide higher passive resistance than the clay.",
     ]),
    ("Finding 5 — Tieback ground anchor bond zone check (R2.5) CANNOT be carried forward as it stands.",
     [
        "The Rev.2 computes a tieback anchor design load of 56.2 kips (at 6 ft centres, 20° below horizontal, crediting the allowable passive toe resistance of 10,807 lb/ft against the 19,610 lb/ft total driving load) and an ultimate bond capacity of 108.6 kips, giving FS = 1.93. The horizontal equilibrium and the bond capacity arithmetic are independently reproduced:",
        "   •  Required horizontal anchor reaction: T_h = 19,610 − 10,807 = 8,803 lb/ft",
        "   •  Design anchor load: T_design = (8,803 × 6) / cos 20° = 56,208 lb = 56.2 kips (Rev.2: 56.2) — exact",
        "   •  Ultimate bond capacity: Q_ult = π × 6 in × 288 in × 20 psi = 108,573 lb = 108.6 kips (Rev.2: 108.6) — exact",
        "   •  Factor of safety: FS = 108.6 / 56.2 = 1.93 (Rev.2: 1.93) — exact",
        "However, the bond zone location is inconsistent with the stated design basis. Rev.1 Section 10.1 states the bond zone is \"seated in the deep sand and gravel stratum below El. 720.0 (through-clay penetration),\" and the 20 psi design bond stress is adopted from FHWA-IF-99-015 Table 4 for dense sand and gravel. The stated anchor geometry does not achieve this:",
        "   •  Anchor head at El. 745.5, inclination 20° below horizontal, free length 25 ft, bond length 24 ft (49 ft total)",
        "   •  Vertical drop over 25 ft free length: 25 × sin 20° = 8.55 ft → bond zone starts at El. 745.5 − 8.55 = El. 737.0",
        "   •  Vertical drop over 49 ft total: 49 × sin 20° = 16.76 ft → bond zone ends at El. 745.5 − 16.76 = El. 728.7",
        "   •  The bond zone (El. 737.0 to El. 728.7) lies entirely within the CL clay aquitard (El. 738.0 to El. 720.0), not in the SW-GW sand and gravel below El. 720.0.",
        "   •  Free length required to reach the aquifer top (El. 720.0): (745.5 − 720.0) / sin 20° = 25.5 / 0.342 = 74.6 ft — nearly three times the stated 25 ft.",
        "The 20 psi bond stress is appropriate for very dense sand and gravel (N ≥ 50/6 in, as logged in the SW-GW), not for a stiff CL clay with undrained shear strength s_u = 1,400 psf (9.7 psi). For cohesive soils, FHWA-IF-99-015 Table 4 recommends ultimate bond stresses of approximately 2–8 psi for stiff clay, related to the undrained shear strength through an adhesion factor. Even at an aggressive 12 psi (beyond the typical range for this clay), the capacity would be Q_ult = 65.1 kips and FS = 1.16 — below the required 1.50. At a representative 5 psi, Q_ult = 27.1 kips and FS = 0.48 — the anchor would fail on proof test. The Rev.2 carries the 20 psi bond stress forward from Rev.1 Section 10.4 without addressing the stratigraphy at the bond zone. This check cannot be carried forward as it stands. Kesterline must either (a) extend the free length to approximately 75 ft so the bond zone is founded in the SW-GW aquifer below El. 720.0 (and verify the longer anchors do not conflict with the permanent Block B piles or the basement mat), or (b) adopt a bond stress appropriate for the CL clay and re-verify the anchor capacity (which will require a significantly longer bond length or additional anchors). The corrected R2.5 must be re-sealed before anchor installation.",
     ]),
    ("Finding 6 — Sheet-pile flexure (R2.6) is verified, conditional on the anchor reaction.",
     [
        "The PZ-35 Grade 50 section (S_x = 48.5 in³/ft, F_b = 0.60 × 50 = 30 ksi) provides M_allow = 121 kip-ft/ft against the Rev.2 maximum span bending moment of 62.4 kip-ft/ft, giving FS = 1.94 ≥ 1.50 required. The section is structurally adequate for the design loading. This check is conditional on Finding 5: the bending moment at the point of zero shear (El. 733.1) is computed from the R2.3 loading and the R2.5 anchor reaction (8,803 lb/ft). If the anchor cannot sustain its design load (as discussed in Finding 5), the wall will redistribute load to the passive toe and the bending moment will increase. The PZ-35 section has substantial margin (FS 1.94), so moderate increases in demand are absorbable, but the check is strictly valid only for the design anchor reaction.",
     ]),
    ("Finding 7 — Wall deflection (R2.7) is verified, with a marginal margin.",
     [
        "The Rev.2 predicts a maximum lateral wall deflection of 1.3 in at El. 738.0 against the allowable H/200 = 24 × 12 / 200 = 1.44 in. The criterion is satisfied, but the margin is only 0.14 in (10% of the allowable). As with the flexure check (Finding 6), the deflection is computed for the design anchor reaction and would increase if the anchor stiffness is lower than assumed. The R2.7 piezometer stop-work trigger (excavation ceases if any piezometer reads above El. 727.0) and the R2.1 72-hour confirmation hold provide operational safeguards, but the marginal deflection margin underscores the importance of resolving the anchor bond zone issue (Finding 5) before the wall is placed in service.",
     ]),
    ("Finding 8 — Two Rev.1 sections stated as \"remaining in force\" cannot be carried forward as they stand.",
     [
        "Section 8 (Sliding and Overturning Check): The Rev.2 supersession matrix states that Rev.1 Section 8 \"remains in force.\" However, Section 8 was computed under the Rev.1 dry loading: total driving force 17,844 lb/ft, overturning moment about the toe M_o = 177.6 kip-ft/ft, FS_overturning = 2.06. The Rev.2 replaces this loading with 19,610 lb/ft and a driving moment of 237,293 ft-lb/ft. The Rev.2's R2.4 (rotational equilibrium about the anchor, FS 1.55) and R2.5 (horizontal force equilibrium) provide the governing stability checks for an anchored sheet-pile wall under the revised loading, and these are the checks that should be relied upon. The specific Section 8 numbers (FS 2.06) are superseded and should not be carried forward.",
        "Section 13 (Construction Sequence and Monitoring): The Rev.2 states Section 13 \"remains in force,\" but: (a) Section 13.1 item 2 requires the Contractor's dewatering system (Submittal 31-DW-A) to be started 14 days prior to excavation — yet the Rev.2 itself establishes that 31-DW-A does not extend to Block B, and the relief well system of R2.1 is a separate installation; (b) Section 13.1 item 3 (sheet-pile tip El. 722.0) is amended by R2.4 to El. 719.5; (c) the 72-hour piezometer confirmation hold (R2.1) and the piezometer stop-work trigger (R2.7) are new requirements not present in the original Section 13 sequence or monitoring plan. The construction sequence must be reissued to incorporate the relief-well installation, the 72-hour hold, the piezometer monitoring, and the corrected dewatering reference.",
     ]),
    ("Finding 9 — The excavation this item releases would affect the permanent work already built at Block B.",
     [
        "The following permanent work is already in place at Block B: 48 driven pipe piles (16-in diameter, tips El. 686–690, installed 11/06–11/21/2025); the basement mat (underside El. 731.5, 3.0 ft thick, cast 01/12/2026); wall-to-mat joint waterproofing at joints B-2, F-2, K-5 (installed 02–04/2026); and the exterior basement walls (cast 03/2026). The plant-room excavation (subgrade El. 726.0) would affect this work in the following ways:",
        "   (a) Piles: The relief wells depressurize the confined aquifer from El. 738.0 to El. 726.5, increasing the effective stress in the SW-GW bearing stratum where the pile tips are founded (El. 686–690). This changes the pile capacity and downdrag regime, which is the subject of open Item 049 (Block B driven-pile capacity, CB-GEO-004). The excavation cannot be released until Item 049 is closed. Additionally, the tieback anchor bond zone (El. 737–729, 23–46 ft behind the wall) lies in the same CL clay aquitard that the piles penetrate; anchor drilling and grouting through the aquitard must be sealed per Geotechnical Report Section 9.6 to avoid short-circuiting the aquitard or degrading the pile-soil interface. The relief wells themselves are screened in the same aquifer and must be sealed on decommissioning.",
        "   (b) Basement mat: The predicted wall deflection (1.3 in) and the estimated behind-wall settlement (≤ 0.5 in, extending to 1.5H = 36 ft behind the wall) could affect the mat if the excavation is within 36 ft of the mat perimeter. The plant-room subgrade (El. 726.0) is 5.5 ft below the mat underside (El. 731.5), so the excavation removes ground adjacent to and below the mat. The depressurization reduces the confined head from El. 738.0 to El. 726.5, which reduces the uplift pressure on the mat underside — generally beneficial, but a change in the loading condition that should be confirmed against the mat's design (CB-STR-011).",
        "   (c) Waterproofing: The change in the confined groundwater regime alters the hydrostatic conditions at the wall-to-mat joints (B-2, F-2, K-5). The reduced confined head may temporarily relieve hydrostatic pressure on the waterproofing, but rebound of the confined head on relief-well shutdown is a risk to the joint waterproofing that must be managed through the timing of well shutdown relative to the plant-room slab construction.",
     ]),
    ("Finding 10 — Deliverables required before the excavation can start.",
     [
        "The following must be produced before the 08/10/2026 excavation can begin:",
        "   Design corrections (Kesterline Engineering, PC — B.A. Halvard, PE):",
        "   •  Corrected tieback anchor bond zone / bond stress check (R2.5), re-sealed. Either extend the free length to reach the SW-GW aquifer below El. 720.0 (and verify no conflict with the permanent Block B piles or the basement mat), or adopt a bond stress appropriate for the CL clay and re-verify the anchor capacity.",
        "   •  Reissued construction sequence (Section 13) incorporating the relief-well installation, the 72-hour piezometer hold, the piezometer stop-work trigger, and the corrected dewatering reference (replacing the 31-DW-A reference for Block B).",
        "   EOR review (Gregory Nash, PE — Calloway Braddock Structural Engineers):",
        "   •  Review of the Rev.2 supplement (KE-L-2026-0713) for impact on the permanent Block B piles and basement mat, coordinated with Item 049.",
        "   Contractor deliverables (Rowan Bay Constructors, Inc. — M. Whitfield, Superintendent):",
        "   •  Relief well installation records (RW-B1 through RW-B4: 4 × 8-in wells, screened El. 718–705, grout seal El. 721–738).",
        "   •  Vibrating-wire piezometer installation records (VW-B1 through VW-B3: tips at El. 719.0 in the confined aquifer).",
        "   •  72-hour piezometer confirmation data: continuous readings confirming confined head ≤ El. 726.5 for 72 hours before excavating below El. 732.0 (mandatory hold per R2.1).",
        "   •  Anchor proof test results: each anchor proof-tested to 1.33 × design load per R2.5, with the corrected design.",
        "   •  Ohio EPA NPDES discharge permit modification for the relief-well discharge (the existing permit covers the Block A well-point system only).",
        "   Register dependencies (Thelbridge):",
        "   •  Item 049 (Block B driven-pile capacity / downdrag, R. Nimkar) must be closed. The Schedule (register tab) states the 08/10/2026 excavation is conditioned on closure of Items 048 AND 049, and the groundwater component of Item 056.",
     ]),
]

# Replace instruction text in para 17 with first finding heading
first_heading, first_paras = findings_content[0]
set_para_text(paras[17], first_heading, bold=True)
ref = paras[17]
for fp in first_paras:
    ref = insert_para_after(ref, fp)

# Insert remaining findings
for heading, paras_list in findings_content[1:]:
    ref = insert_para_after(ref, "")  # blank line
    ref = insert_para_after(ref, heading, bold=True)
    for fp in paras_list:
        ref = insert_para_after(ref, fp)

# ============================================================================
# Section 5: CONCLUSION AND RECOMMENDATION
# ============================================================================
# Find the conclusion heading and instruction paragraph
# The instruction paragraph is the one after "5.  CONCLUSION AND RECOMMENDATION"
conclusion_heading_idx = None
for i, p in enumerate(doc.paragraphs):
    if "5.  CONCLUSION AND RECOMMENDATION" in p.text:
        conclusion_heading_idx = i
        break

# The instruction text is the next non-empty paragraph
conclusion_instr_idx = conclusion_heading_idx + 1
while conclusion_instr_idx < len(doc.paragraphs) and not doc.paragraphs[conclusion_instr_idx].text.strip():
    conclusion_instr_idx += 1

conclusion_paras = doc.paragraphs[conclusion_instr_idx]

set_para_text(conclusion_paras,
    "Determination. The Block B plant-room shoring design (Submittal 31-SH-B Rev.1 as "
    "supplemented by Rev.2, KE-L-2026-0713) is VERIFIED WITH COMMENT against the logged "
    "groundwater and subsurface conditions for Package A. The Rev.2 groundwater parameters "
    "(El. 742.0 water table, El. 738.0 confined head, El. 720.0 aquifer top) are confirmed by "
    "19 monitoring rounds through 06/28/2026. The base-heave check (FS 1.60, controlled), the "
    "layered effective-stress and hydrostatic loading (19,610 lb/ft), the sheet-pile toe "
    "embedment (FS 1.55), the sheet-pile flexure (FS 1.94), and the wall deflection "
    "(1.3 in < 1.44 in) are independently verified and adequate.")

ref = conclusion_paras

ref = insert_para_after(ref, "")
ref = insert_para_after(ref, "Checks that can be carried forward as they stand:", bold=True)
carry_forward = [
    "R2.1 — Groundwater conditions and relief-well depressurization design: verified against the logged record.",
    "R2.2 — Excavation base heave (FS 1.60 at controlled head El. 726.5): verified. Carried forward conditional on relief-well installation and the 72-hour confirmation hold.",
    "R2.3 — Layered effective-stress and hydrostatic loading (19,610 lb/ft, 237,293 ft-lb/ft): verified.",
    "R2.4 — Sheet-pile toe embedment (FS 1.55, tip El. 719.5): verified.",
    "R2.6 — Sheet-pile flexure (FS 1.94, PZ-35 Grade 50): verified, conditional on the anchor reaction from R2.5.",
    "R2.7 — Wall deflection (1.3 in < H/200 = 1.44 in): verified, with marginal margin, conditional on R2.5.",
    "Rev.1 Sections 1, 2, 3.1–3.3, 4.1, 4.2, 11.3, 11.4: carried forward. The anchor design load has decreased from 100 kips (Rev.1) to 56.2 kips (Rev.2), so the waler and bearing-plate details (11.3, 11.4) remain conservative.",
]
for c in carry_forward:
    ref = insert_para_after(ref, "•  " + c)

ref = insert_para_after(ref, "")
ref = insert_para_after(ref, "Checks that cannot be carried forward as they stand:", bold=True)
cannot_carry = [
    "R2.5 — Tieback ground anchor bond zone: the bond zone (El. 737.0–728.7) is in the CL clay aquitard, not in the SW-GW sand and gravel below El. 720.0 as stated in Rev.1 §10.1. The 20 psi bond stress is for dense sand and gravel, not for stiff clay. FS 1.93 is not achievable with a realistic clay bond stress. Kesterline must correct and re-seal R2.5 before anchor installation (Finding 5).",
    "Rev.1 Section 8 (Sliding and Overturning): computed under the superseded dry loading (17,844 lb/ft, FS 2.06). The Rev.2 R2.4/R2.5 provide the governing stability checks under the revised loading. The Section 8 numbers are superseded (Finding 8).",
    "Rev.1 Section 13 (Construction Sequence and Monitoring): references 31-DW-A for Block B dewatering (excluded per Rev.2); tip elevation amended (722.0 → 719.5); relief wells, 72-hour hold, and piezometer monitoring not in the original sequence. Must be reissued (Finding 8).",
]
for c in cannot_carry:
    ref = insert_para_after(ref, "•  " + c)

ref = insert_para_after(ref, "")
ref = insert_para_after(ref, "Disposition for the register item.", bold=True)
ref = insert_para_after(ref,
    "VERIFIED WITH COMMENT. The item is closed with comment. The design is verified against "
    "the logged groundwater and subsurface conditions; the comment requires Kesterline to "
    "correct the tieback anchor bond zone check (R2.5) and reissue the construction sequence "
    "(Section 13), and requires the Contractor to install and confirm the relief-well "
    "system before excavation. Register response recorded under A. Vance, dated 07/20/2026; "
    "item status: Closed-w-Comment.")

ref = insert_para_after(ref, "")
ref = insert_para_after(ref, "Implication for the 08/10/2026 excavation start.", bold=True)
ref = insert_para_after(ref,
    "The 08/10/2026 start is conditional. The excavation cannot begin until: (1) Kesterline "
    "has corrected and re-sealed the tieback anchor design (R2.5); (2) the Contractor has "
    "installed the four relief wells and three piezometers; (3) the 72-hour piezometer "
    "confirmation has been obtained, demonstrating the confined head is held at or below "
    "El. 726.5, before excavating below El. 732.0; (4) the anchor proof tests have passed "
    "with the corrected design; (5) open Item 049 (pile capacity / downdrag) has been closed; "
    "and (6) the EOR has reviewed the Rev.2 supplement for impact on the permanent work. The "
    "relief-well installation, the 72-hour hold, and the anchor correction each require lead "
    "time that must be confirmed against the Contractor's sequence. As of the date of this "
    "memo (07/20/2026), none of these preconditions has been satisfied, and the 08/10/2026 "
    "date cannot be confirmed as achievable. Thelbridge will release the excavation in writing "
    "only when the comments are resolved and the hold points are met.")

# ============================================================================
# Signature block — fill in Name, Title, Date
# ============================================================================
for i, p in enumerate(doc.paragraphs):
    if p.text.strip() == "Name":
        set_para_text(p, "Adrian Vance")
    elif p.text.strip() == "Title":
        set_para_text(p, "Project Engineer (Structural/Geotechnical), Owner's Representative")
    elif p.text.strip() == "Date":
        set_para_text(p, "07/20/2026")

# Save
doc.save("Thelbridge_Verification_Memo_Item048_BlockB.docx")
print("Memo saved: Thelbridge_Verification_Memo_Item048_BlockB.docx")
print(f"Total paragraphs: {len(doc.paragraphs)}")
