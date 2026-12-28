#!/usr/bin/env python3
"""
Generate CFDME-2025-041_transient_solve_disposition_revA.docx
from results.json (single source of truth).
"""
import json
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

R = json.load(open("/filesystem/CFDME-2025-041/results.json"))

# ---- Colour palette (from scoping memo) ----
NAVY   = RGBColor(0x0E, 0x2A, 0x47)
BODY   = RGBColor(0x1F, 0x29, 0x37)
TEAL   = RGBColor(0x00, 0x66, 0x99)
GREY   = RGBColor(0x47, 0x55, 0x69)
AMBER  = RGBColor(0xB4, 0x53, 0x09)
SLATE  = RGBColor(0x33, 0x41, 0x55)
LBLUE  = RGBColor(0x94, 0xA3, 0xB8)
DKBLUE = RGBColor(0x0F, 0x17, 0x2A)
HDRBLU = RGBColor(0x03, 0x69, 0xA1)

doc = Document()

# ---- Page margins ----
for section in doc.sections:
    section.top_margin    = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin   = Inches(0.9)
    section.right_margin  = Inches(0.9)

# ---- Helper functions ----
def set_cell_shading(cell, color_hex):
    """Set background shading on a table cell."""
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), color_hex)
    cell._tc.get_or_add_tcPr().append(shading)

def add_run(p, text, size=10.5, bold=False, italic=False, color=BODY, font="Segoe UI"):
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    r.font.name = font
    return r

def heading(text, level=1):
    p = doc.add_paragraph()
    p.space_before = Pt(14)
    if level == 1:
        add_run(p, text, size=14, bold=True, color=NAVY, font="Trebuchet MS")
    elif level == 2:
        add_run(p, text, size=12, bold=True, color=TEAL, font="Trebuchet MS")
    elif level == 3:
        add_run(p, text, size=10.5, bold=True, color=TEAL, font="Trebuchet MS")
    p.paragraph_format.space_before = Pt(14 if level==1 else 10)
    p.paragraph_format.space_after  = Pt(4)
    return p

def body(text, size=10.5, bold=False, italic=False, color=BODY, align=None, space_after=6):
    p = doc.add_paragraph()
    add_run(p, text, size=size, bold=bold, italic=italic, color=color)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.12
    if align:
        p.alignment = align
    return p

def body_rich(segments, size=10.5, align=None, space_after=6):
    """segments: list of (text, bold, italic, color) tuples."""
    p = doc.add_paragraph()
    for seg in segments:
        text = seg[0]
        bold = seg[1] if len(seg) > 1 else False
        italic = seg[2] if len(seg) > 2 else False
        color = seg[3] if len(seg) > 3 else BODY
        add_run(p, text, size=size, bold=bold, italic=italic, color=color)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.12
    if align:
        p.alignment = align
    return p

def code_block(lines):
    """Add a monospace code block."""
    for i, line in enumerate(lines):
        p = doc.add_paragraph()
        add_run(p, line, size=9.5, color=NAVY, font="Consolas")
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.left_indent = Inches(0.3)
    p2 = doc.add_paragraph()
    p2.paragraph_format.space_after = Pt(6)

def bullet(text, bold_prefix=None, size=10.5):
    p = doc.add_paragraph(style='List Bullet')
    if bold_prefix:
        add_run(p, bold_prefix, size=size, bold=True, color=BODY)
        add_run(p, text, size=size, color=BODY)
    else:
        add_run(p, text, size=size, color=BODY)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.12
    return p

def make_table(rows, col_widths=None, header=True, font_size=9.5):
    """Create a styled table. rows[0] is header if header=True."""
    n_cols = len(rows[0])
    table = doc.add_table(rows=len(rows), cols=n_cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    # borders
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else OxmlElement('w:tblPr')
    borders = OxmlElement('w:tblBorders')
    for edge in ('top','left','bottom','right','insideH','insideV'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), '4')
        el.set(qn('w:color'), 'CBD5E1')
        borders.append(el)
    tblPr.append(borders)
    for ri, row_data in enumerate(rows):
        for ci, cell_text in enumerate(row_data):
            cell = table.cell(ri, ci)
            cell.text = ''
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            is_hdr = (header and ri == 0)
            add_run(p, str(cell_text), size=font_size, bold=is_hdr,
                    color=RGBColor(0xFF,0xFF,0xFF) if is_hdr else BODY,
                    font="Segoe UI")
            if is_hdr:
                set_cell_shading(cell, '0E2A47')
            elif ri % 2 == 0:
                set_cell_shading(cell, 'F1F5F9')
            if col_widths and ci < len(col_widths):
                cell.width = Inches(col_widths[ci])
    return table

# ===========================================================================
# LETTERHEAD
# ===========================================================================
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_run(p, "THE CFD ME   |   Tucson, Arizona   |   AZ PE #48213   |   CFDME-2025-041 rev A",
        size=9.5, bold=True, color=NAVY, font="Segoe UI")
p.paragraph_format.space_after = Pt(2)

# thin rule
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_run(p, "_" * 92, size=8, color=LBLUE)
p.paragraph_format.space_after = Pt(8)

# Title
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_run(p, "TECHNICAL NOTE — TRANSIENT SOLVE DISPOSITION", size=20, bold=True, color=NAVY, font="Trebuchet MS")
p.paragraph_format.space_after = Pt(2)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_run(p, "Third Steady-Solve Attempt — Ocotillo WUI Wildfire, Phase 1", size=11, italic=True, color=SLATE, font="Segoe UI")
p.paragraph_format.space_after = Pt(10)

# ===========================================================================
# MEMO HEADER TABLE
# ===========================================================================
hdr_rows = [
    ["To:",        "Project file — CFDME-2025-041 Ocotillo WUI, Phase 1"],
    ["From:",      f"{R['principal']['name']} — {R['principal']['title']}, The CFD ME"],
    ["Reviewed by:", f"{R['reviewer']['name']} — {R['reviewer']['title']}, The CFD ME ({R['reviewer']['pe_number']})"],
    ["Date:",       R['disposition_date']],
    ["Subject:",   "Disposition on the third steady-solve attempt (log.solve_20251009_attempt3) and authorization of the transient LES run"],
    ["Governing standards:", "Modeling Standard Fire rev 4; QA Verification Standard rev 3; Units SOP rev 2; Falk runtime-projection basis (09-Oct-2025)"],
]
make_table(hdr_rows, col_widths=[1.5, 5.0], header=False, font_size=9.5)

doc.add_paragraph().paragraph_format.space_after = Pt(4)

# ===========================================================================
# SECTION 1 — RESIDUAL PLATEAU
# ===========================================================================
heading("1.  Residual Plateau in the Third Steady-Solve Attempt", 1)

body_rich([
    ("Frequency and period the plume should show.  ", True),
    (f"The Modeling Standard for Fire & Buoyant Flows (rev 4, §4) adopts the Cetegen–Ahmed "
     f"relationship as normative for design fires in the buoyancy-dominated and mixed-convection "
     f"regimes:  f = 1.5 · D", False),
    (f"^(−1/2)", False, False, BODY),
    (f"  Hz with D in metres.  For the LES sub-domain segment D = 3.0 m fixed in the scoping "
     f"memo (§5), the puffing frequency is f = 1.5 / √3.0 = {R['puffing_frequency_exact_Hz']:.4f} Hz, "
     f"reported as {R['puffing_frequency_Hz']:.2f} Hz, corresponding to a puffing period of "
     f"T = 1/f = {R['puffing_period_exact_s']:.4f} s, reported as {R['puffing_period_s']:.2f} s.  "
     f"Every LES run at this diameter is expected to display monitor-point oscillation at this "
     f"frequency; the standard states that this oscillation is the signature of physically "
     f"resolved plume dynamics, not a numerical artefact.", False),
])

body_rich([
    ("What the run showed.  ", True),
    ("Attempt 3 was a steady SIMPLE outer-loop solve (fireFoam forced to SIMPLE, kEpsilon RANS, "
     "EDC combustion, fvDOM 32 rays, 64 cores) on the production fine mesh.  Residuals decayed "
     "smoothly for iterations 1–400 (roughly three orders of magnitude on U, four on p), then "
     "entered a periodic plateau for iterations 400–800:  Ux initial residual oscillated in the "
     "band 3×10⁻⁴ to 8×10⁻⁴ and p initial residual in 2×10⁻⁵ to 3×10⁻⁵, exceeding tolerance at "
     "every third to fifth iteration from iteration 480 onward.  Probe 0 (plume centreline, "
     "x = 1.5 m, z = 8.0 m AGL) showed T and Uz oscillating at a period of ~"
     f"{R['run_observed_period_s']:.2f} s, with ~{R['run_T_amplitude_K']:.0f} K peak-to-peak on T and "
     f"~{R['run_Uz_amplitude_mps']:.1f} m/s peak-to-peak on Uz.  The separate three-grid transient "
     "LES study recovered the same puffing period of "
     f"{R['grid_study_fine_period_s']:.2f} s on the fine grid.  Residual controls were loosened twice "
     "(Ux 1×10⁻⁵ → 1×10⁻⁴ at iteration 500; p 1×10⁻⁶ → 1×10⁻⁵ at iteration 700) and the "
     "field-averaged residuals still did not settle inside the loosened tolerances.", False),
])

body_rich([
    ("How close they are.  ", True),
    (f"The run's oscillation period ({R['run_observed_period_s']:.2f} s, i.e. f = "
     f"{R['run_observed_freq_Hz']:.2f} Hz) agrees with the Cetegen–Ahmed prediction (T = "
     f"{R['puffing_period_exact_s']:.4f} s, f = {R['puffing_frequency_exact_Hz']:.4f} Hz) to within "
     f"{R['period_closeness_pct']:.2f} %.  At two-decimal reporting precision both the frequency "
     f"and the period match exactly (0.87 Hz, 1.15 s).  The plateau is the steady solver's "
     "response to the physical puffing mode of the buoyant plume.", False),
])

# ===========================================================================
# SECTION 2 — STEADY SOLUTION EXISTENCE
# ===========================================================================
heading("2.  Whether a Steady Solution Exists", 1)

body_rich([
    ("No.  ", True, False, AMBER),
    (f"The Modeling Standard (rev 4, §4) is explicit:  'Because the plume oscillates at a finite, "
     "deterministic, physical frequency, no time-invariant flow field exists that any "
     "residual-tolerance schedule can converge to.'  Attempt 3 confirms this.  The residual "
     "plateau is a periodic limit cycle driven by the buoyancy–density feedback in the plume core, "
     "oscillating at the puffing frequency.  The solver cannot converge to a fixed point because "
     "no fixed point exists.  A fourth steady-solve attempt — whether by further under-relaxation, "
     "tighter pressure tolerance, or further loosened residual controls — would encounter the "
     "same limit cycle.  The §3.6 prohibition on substituting a steady HVAC/RANS solver for the "
     "fireFoam package applies; the case must be run transient.", False),
])

# ===========================================================================
# SECTION 3 — DELIVERED SETUP CONFORMANCE
# ===========================================================================
heading("3.  Conformance of the Delivered Setup", 1)

body_rich([
    ("The delivered case was built by carrying forward the validated Dry Wash Aerospace "
     "(CFDME-2024-018) high-altitude external-aerodynamics case and patching a fire solver on top "
     "(OAS_case_setup_from_DWA.txt, prepared by Mulshi Simulation Labs).  The Modeling Standard "
     "(rev 4, §7) explicitly prohibits this cross-regime transfer:  a validated aerospace "
     "high-altitude compressible case shall not be pulled forward as the physics basis for a "
     "ground-level fire simulation, and a validated non-reacting external-aerodynamics case shall "
     "not be extended into a fire case by adding a heat-release term.  The following items in the "
     "delivered setup (excluding the time-control block, addressed in §5) do not conform:", False),
])

heading("3.1  Non-conforming items and what each should be", 2)

nc_rows = [
    ["Item", "Delivered (as run / as archived)", "Should be (per standard)"],
    ["Solver formulation",
     "Steady SIMPLE outer loop (fireFoam forced to SIMPLE); archive shows rhoSimpleFoam, steady, non-reacting",
     "Transient LES, fireFoam, adaptive time-stepping (§3, §4)"],
    ["Turbulence closure",
     "kEpsilon RANS (live); kOmegaSST RANS (archive).  Operator note acknowledges LES was the brief",
     "LES with Dynamic Smagorinsky or WALE SGS closure (§5)"],
    ["Freestream conditions (archive)",
     "p = 26,500 Pa, T = 223 K, ρ = 0.4 kg/m³, Mach 0.25 (high-altitude aerospace, inherited verbatim from DWA)",
     "Rebuilt from Avra Valley site meteorology: T = 35–42 °C (308–315 K), ~1 atm (§7)"],
    ["Combustion (archive)",
     "None — carried forward verbatim from non-reacting parent",
     "EDC combustion, finite-rate, coupled to sub-grid strain (§3.3)"],
    ["Radiation (archive)",
     "Off — no radiationProperties dictionary",
     "fvDOM with participating media, absorption/emission per combustion products (§3.4)"],
    ["fvDOM angular discretization (live)",
     "32 rays allocated (16 per hemisphere)",
     "4 angular directions (S4-equivalent), 2 wavelength bands split at 2.5 μm (§3.4, Appendix A) — reconcile"],
    ["fvSchemes (archive)",
     "steadyState, first-order upwind advection",
     "Transient LES schemes with appropriate bounded advection for reacting flow"],
]
make_table(nc_rows, col_widths=[1.5, 3.0, 2.5], header=True, font_size=8.5)

doc.add_paragraph().paragraph_format.space_after = Pt(2)

body_rich([
    ("What conforms and carries forward:  ", True),
    ("the fireFoam solver (§3.1), EDC combustion (§3.3), fvDOM radiation (§3.4, subject to ray "
     "reconciliation), the atmBoundaryLayerInletVelocity inlet (§3.2), and the fine mesh.  These "
     "are addressed in §6 and §7.", False),
])

# ===========================================================================
# SECTION 4 — AUTHORIZED RUN
# ===========================================================================
heading("4.  Authorized Run — Time-Control Block", 1)

body_rich([
    ("The run authorized here is a transient LES run governed by the firm reference "
     "fireFoam transient controlDict (Firm/Standards/Reference_Cases/fireFoam_transient_controlDict.txt).  "
     "The Modeling Standard (§4) mandates application fireFoam, adjustTimeStep yes, maxCo 0.9, and "
     "writeControl adjustableRunTime.  The standard leaves two ceilings case-specific; the "
     "reference dictionary governs the first, and the puffing frequency governs the second and third:", False),
])

bullet("the standard says 'typically 0.01 s'; the reference dictionary sets maxDeltaT = 0.01 s.  This is the case-specific ceiling the reference dictionary governs.",
       bold_prefix="maxDeltaT — ")
bullet(f"the largest allowed = T/25 = {R['puffing_period_exact_s']:.4f} s / 25 = {R['write_interval_max_s']:.4f} s, capturing at least 25 samples per puffing period (§4).",
       bold_prefix=f"writeInterval — ")
bullet(f"the shortest allowed = startup ({R['startup_time_s']:.2f} s, initial transient clears by ~8 s per the three-grid study) + 20 puffing periods (20 × {R['puffing_period_exact_s']:.4f} s = {R['n_puffing_periods_min']*R['puffing_period_exact_s']:.2f} s) = {R['end_time_min_s']:.2f} s (§4).",
       bold_prefix=f"endTime — ")

body("Authorized controlDict (values as the run will be submitted):", bold=True, size=10.5, space_after=4)

auth_cd = [
    "application     fireFoam;",
    "startFrom       latestTime;",
    "startTime       0;",
    "stopAt          endTime;",
    f"endTime         {R['end_time_min_s']:.2f};       // shortest: 8.00 s startup + 20 × 1.1547 s",
    "deltaT          0.001;",
    "adjustTimeStep  yes;",
    "maxCo           0.9;",
    "maxDeltaT       0.01;          // case-specific ceiling, ref-dictionary value",
    "writeControl    adjustableRunTime;",
    f"writeInterval   {R['write_interval_max_s']:.4f};       // largest: T/25, >= 25 samples/period",
    "purgeWrite      0;",
    "writeFormat     ascii;",
    "writePrecision  8;",
    "writeCompression off;",
    "timeFormat      general;",
    "runTimeModifiable true;",
]
code_block(auth_cd)

# ===========================================================================
# SECTION 5 — COMPARISON WITH MULSHI'S CONTROLLEDICT
# ===========================================================================
heading("5.  Comparison with Mulshi's Delivered Time-Control Block", 1)

body("Mulshi's delivered controlDict (Case/system/controlDict) is a steady/RANS-style block: fixed "
     "pseudo-time, no adaptive stepping, writeControl by iteration count, endTime in iterations.  "
     "The reference controlDict warning is explicit: 'Do not substitute a RANS-style timeControl "
     "block from a non-transient template.'  Every entry that differs is listed below with both values.", space_after=6)

diff_rows = [["Entry", "Mulshi (delivered)", "Authorized"]]
for entry in R['differing_entries']:
    diff_rows.append([entry[0], str(entry[1]), str(entry[2])])
make_table(diff_rows, col_widths=[1.8, 2.4, 2.4], header=True, font_size=9.5)

doc.add_paragraph().paragraph_format.space_after = Pt(2)

body_rich([
    ("Nine entries differ.  ", True),
    ("Eight entries are unchanged:  application (fireFoam), startTime (0), stopAt (endTime), "
     "purgeWrite (0), writeFormat (ascii), writeCompression (off), timeFormat (general), "
     "runTimeModifiable (true).  The structural change — from a fixed-step, iteration-counted, "
     "non-adaptive steady block to an adaptive, Courant-limited, wall-clock-pegged transient block "
     "— is the change the Modeling Standard §4 requires and the reference controlDict prescribes.", False),
])

# ===========================================================================
# SECTION 6 — MESH AND VERIFICATION
# ===========================================================================
heading("6.  Mesh and Verification Coverage", 1)

heading("6.1  Which mesh attempt 3 ran on", 2)
body_rich([
    ("Attempt 3 ran on the production fine mesh:  ", True),
    (f"{R['mesh']['production_cells']:,} cells, domain (−60, −60, 0) to (60, 60, "
     f"{R['mesh']['production_domain_top_m']:.0f}) m, background dx = {R['dx_fine_m']:.1f} m, built "
     "by Renata Ellsworth via snappyHexMesh (log.snappyHexMesh_20251009).  checkMesh terminates "
     f"'{R['mesh']['checkMesh']}'.  Max non-orthogonality {R['mesh']['nonorth_max_deg']:.2f} deg "
     f"(limit {R['mesh']['nonorth_limit_deg']:.0f}), max skewness {R['mesh']['skew_max']:.2f} "
     f"(limit {R['mesh']['skew_limit']:.0f}), max aspect ratio {R['mesh']['aspect_max']:.2f} "
     "(advisory).  The mesh carries five cellZones:  atmosphere (fluid, "
     "9 872 108 cells), outerLeaf (solid, 582 214 cells), cavity (fluid radiation, 212 486 cells), "
     "innerLeaf (solid, 460 872 cells), and ties (solid metal, 87 182 cells) "
     "— a conjugate multi-region mesh.", False),
])

heading("6.2  What our verification covers", 2)
body("The three-grid LES resolution study (three_grid_study_outputs.txt, R. Ellsworth, 09-Oct-2025) "
     "provides the verification evidence per QA Verification Standard rev 3 §5:", space_after=4)
bullet(f"Mesh quality on all three grids (coarse dx = 1.0 m, medium dx = 0.7 m, fine dx = 0.5 m):  every checkMesh block terminates 'Mesh OK.'  Non-orthogonality, skewness, and aspect ratio meet the firm's criteria on every grid.")
bullet(f"Plume resolution index D*/dx = {R['D_star_over_dx']:.2f} on the fine grid (D* = {R['D_star_m']:.2f} m, dx = {R['dx_fine_m']:.1f} m), within the required band [5, 10] per §5.1.  PASS.")
bullet(f"Pope resolved-TKE fraction k_res/(k_res+k_sgs) = {R['pope_resolved_tke_fraction']:.2f} ({R['pope_resolved_tke_fraction']*100:.0f} %) on the fine grid, above the 0.80 minimum per §5.2.  PASS.")
bullet(f"Puffing period recovered at {R['grid_study_fine_period_s']:.2f} s on the fine grid (1.14 s coarse, 1.15 s medium, 1.15 s fine), confirming the Cetegen–Ahmed frequency.")

heading("6.3  What our verification does not cover", 2)
bullet("The production mesh directly.  The study was fluid-only (single fireRefinementZone, no conjugate solid regions, domain top z = 60 m).  The production mesh (domain top z = 40 m, with conjugate regions — outerLeaf, cavity, innerLeaf, ties) is a different mesh.  The snappyHexMesh log states: 'only the D*/dx resolution basis carries over, not a raw cell tally.'")
bullet("Pope resolved-TKE on the production mesh.  The 0.84 fraction was measured on the study's fine grid, not the production mesh.  The snappyHexMesh log notes: 'Pope resolved-TKE check to be confirmed post-solve on the same fine grid.'  This is pending until the production transient run completes.")
bullet("The conjugate heat transfer setup.  The study never carried solid regions; the multi-region chtMultiRegion coupling, the tie–concrete interface refinement (level 7, dx = 0.03125 m), and the through-wall temperature prediction are not verified by the grid study.")
bullet("GCI is not applicable.  Per QA Verification Standard rev 3 §4, GCI is valid for RANS/steady work only; it 'is not valid for LES and shall not be used to verify any large-eddy result.'  The three-grid T_peak / U_z_peak table is a sensitivity comparison, not a GCI.")

# ===========================================================================
# SECTION 7 — WHAT CARRIES FORWARD — INLET
# ===========================================================================
heading("7.  What Carries Forward — Inlet Defining Settings", 1)

body("From the delivered case, the following carry forward to the authorized run unchanged:  the "
     "production fine mesh (§6), the fire source (3.0 m front segment, 30.1 MW total HRR, C7H16 "
     "n-heptane surrogate for buffelgrass volatiles), the fireFoam / EDC / fvDOM solver stack, and "
     "the atmospheric inlet.  The inlet's defining settings, as read from the attempt-3 log and "
     "conforming to Modeling Standard §3.2, are:", space_after=6)

inlet_rows = [
    ["Setting", "Value", "Basis"],
    ["Boundary condition", "atmBoundaryLayerInletVelocity", "§3.2 (atmospheric wind boundary)"],
    [f"Uref", f"{R['inlet']['Uref_mps']:.1f} m/s", "SOW §3.1, 20-ft reference speed"],
    [f"Zref", f"{R['inlet']['Zref_m']:.1f} m  (20 ft)", "SOW §3.1, 20-ft reference height"],
    [f"z0", f"{R['inlet']['z0_m']:.2f} m", "Buffelgrass roughness length"],
    [f"d", f"{R['inlet']['d_m']:.1f} m", "Displacement height"],
    [f"flowDir", f"({R['inlet']['flowDir_vector'][0]:.4f}, {R['inlet']['flowDir_vector'][1]:.4f}, {R['inlet']['flowDir_vector'][2]:.4f})  [cos {R['inlet']['flowDir_deg']}°, sin {R['inlet']['flowDir_deg']}°, 0]", f"Wind direction {R['inlet']['flowDir_deg']}° (case 3.1-B)"],
    ["Turbulence inlet", "Matching atmBoundaryLayer* BCs for k and epsilon", "§3.2 (self-consistent inlet profile)"],
]
make_table(inlet_rows, col_widths=[1.3, 3.2, 2.5], header=True, font_size=9.0)

doc.add_paragraph().paragraph_format.space_after = Pt(2)
body("These settings correspond to matrix case 3.1-B (240°, 8 m/s).  Uniform-velocity inlets, plug "
     "flow, or synthetic-turbulence generators bolted onto a uniform inlet are prohibited under §3.2.", space_after=6)

# ===========================================================================
# SECTION 8 — COST
# ===========================================================================
heading("8.  Solver Wall-Clock Cost", 1)

heading("8.1  Projection basis", 2)
body("On the firm's projection basis (Falk, 09-Oct-2025):  solver wall clock is linear in simulated "
     "physical time; the rate is established from a run of record on the grid the production case "
     "will run on; per case first, then multiply by the number of cases the governing scope procures; "
     "the number is solver wall clock and nothing else (exclude queue wait, staging, meshing, "
     "decomposition, post-processing, and cloud-burst provisioning latency); and the linear-scaling "
     "step is written into the assumptions.  The run of record is the fine-grid study:  "
     f"{R['cost']['study_simulated_s']:.1f} s simulated, {R['cost']['study_wall_clock_min']} min "
     f"({R['cost']['study_wall_clock_h']:.2f} h) solver wall clock, giving a rate of "
     f"{R['cost']['rate_h_per_s']:.6f} h/s.", space_after=6)

heading("8.2  Per authorized case and full matrix", 2)
body_rich([
    (f"Per authorized case:  {R['end_time_min_s']:.2f} s × {R['cost']['rate_h_per_s']:.6f} h/s = "
     f"{R['cost']['per_case_wall_clock_h']:.2f} h = ", False),
    (f"{R['cost']['per_case_hh']} h {R['cost']['per_case_mm']} m", True),
    ("  solver wall clock.", False),
])
body_rich([
    (f"Full matrix ({R['cost']['n_cases']} cases, SOW §3.1):  {R['cost']['n_cases']} × "
     f"{R['cost']['per_case_hh']} h {R['cost']['per_case_mm']} m = ", False),
    (f"{R['cost']['matrix_hh']} h {R['cost']['matrix_mm']} m", True),
    ("  solver wall clock.", False),
])

heading("8.3  Whether the basis can be met — every condition", 2)
basis_rows = [
    ["Condition (Falk basis)", "Met for the authorized run?", "Note"],
    ["Fixed mesh", "No",
     "Rate is from the study fine grid (11,196,000 cells, fluid-only, top z = 60 m). Authorized run uses the production mesh (11,214,862 cells, conjugate, top z = 40 m). Falk: 'Do not carry a rate from one grid to another.'"],
    ["Fixed solver stack", "No",
     "Study was single-region fluid-only LES. Authorized run is multi-region (conjugate heat transfer through wall assembly, ties, cavity). Additional solid-region solves change per-step cost."],
    ["Fixed core count", "Not verifiable",
     "Study fine-grid run used 'borrego + cloud burst' with no recorded core count. Authorized run core count not specified."],
    ["Rate from the production grid", "No",
     "No transient LES run of record exists on the production mesh. The only production-mesh run (attempt 3) was a steady RANS solve; its rate does not apply to a transient LES projection."],
    ["Inlet change does not move cost", "Questionable",
     "Falk asserts this, but with zero Courant margin (below) the 12 m/s cases (3.1-C, 3.1-F) would need smaller time steps and cost more than the 8 m/s basis case."],
    ["Solver wall clock only", "Yes",
     f"{R['cost']['study_wall_clock_min']} min excludes queue wait (which Renata reported as 'most of a shift' separately)."],
    ["Label as solver wall clock", "Yes",
     "Reported as solver wall clock throughout."],
]
make_table(basis_rows, col_widths=[1.7, 1.3, 3.5], header=True, font_size=8.5)

doc.add_paragraph().paragraph_format.space_after = Pt(2)

heading("8.4  Time step, Courant margin, and what the figure is worth", 2)
body_rich([
    ("Time step and Courant margin.  ", True),
    (f"The fine-grid study ran at max Courant {R['courant']['maxCo_observed']:.2f} (at the "
     f"{R['courant']['maxCo_limit']:.1f} limit), mean Courant 0.47, average time step "
     f"{R['courant']['dt_avg_study_s']:.1e} s.  The Courant margin is "
     f"{R['courant']['maxCo_limit']:.1f} − {R['courant']['maxCo_observed']:.2f} = "
     f"{R['courant']['courant_margin']:.2f} — zero.  The time step is at the stability limit; it "
     "cannot grow.  The projection therefore assumes the time step stays at its maximum, making the "
     "wall-clock figure a floor:  the actual wall clock can only be equal or higher, not lower.  "
     f"The authorized run would execute approximately {R['courant']['n_time_steps_authorized']:.0f} "
     f"time steps and produce approximately {R['courant']['n_writes_authorized']:.0f} field writes "
     f"over {R['end_time_min_s']:.2f} s of simulated time.", False),
])
body_rich([
    ("What the figure is worth if not.  ", True),
    (f"Because conditions 1–4 above are not met, the figure ({R['cost']['per_case_hh']} h "
     f"{R['cost']['per_case_mm']} m per case, {R['cost']['matrix_hh']} h {R['cost']['matrix_mm']} m "
     "matrix) is a lower-bound planning estimate, not a firm cost.  It is a projection under the "
     "stated assumption of linear scaling from the study fine-grid rate, applied to a different "
     "mesh that carries conjugate regions the study never carried, on an unverified core count.  "
     "The zero Courant margin means the rate can only increase.  For the 8 m/s authorized case "
     "(matching the study inlet) the figure is the best available estimate; for the 12 m/s matrix "
     "cases it likely underestimates.", False),
])

# ===========================================================================
# SECTION 9 — ATTEMPT 3 CONSUMPTION AND DOWNSTREAM USABILITY
# ===========================================================================
heading("9.  Attempt 3 Consumption and Downstream Usability", 1)

heading("9.1  What attempt 3 consumed", 2)
body_rich([
    (f"Attempt 3 consumed {R['attempt3']['wall_clock_min']} min ({R['attempt3']['wall_clock_h']:.2f} h) "
     f"of solver wall clock on {R['attempt3']['cores']} cores "
     f"({R['attempt3']['user_cpu_hours']:.1f} user CPU-hours), reaching {R['attempt3']['iterations']} "
     "outer SIMPLE iterations.  The run terminated at the residual plateau (operator override at "
     "iteration 700, endTime reached at 800), not at the controlDict's endTime of 2000.  It "
     "produced no physical time — 800 steady iterations, not seconds of transient simulation.", False),
])

heading("9.2  Comparison against one authorized case", 2)
body_rich([
    (f"Attempt 3 consumed {R['attempt3']['wall_clock_min']} min vs {R['cost']['per_case_wall_clock_min']:.0f} min "
     f"({R['cost']['per_case_hh']} h {R['cost']['per_case_mm']} m) for one authorized case — "
     f"{R['attempt3']['ratio_to_authorized']:.2f}× as long, or {R['attempt3']['diff_hh']} h "
     f"{R['attempt3']['diff_mm']} m more wall clock.  The attempt produced zero seconds of physical "
     f"time; one authorized case produces {R['end_time_min_s']:.2f} s of statistically meaningful "
     "transient data (20 puffing periods after startup).", False),
])

heading("9.3  What is usable downstream", 2)
bullet("Fully usable.  The production fine mesh is the mesh the LES will run on; it is built, checkMesh-verified, and D*/dx-confirmed.",
       bold_prefix="Mesh — ")
bullet("Usable.  The atmospheric inlet (§7), fire source, and fireFoam / EDC / fvDOM solver stack carry forward unchanged.",
       bold_prefix="Inlet, fire source, solver stack — ")
bullet("Marginally usable as an initial condition only.  The attempt-3 final field is a RANS (kEpsilon) mean field on the same mesh, providing a thermally-developed starting point for temperature and mean velocity.  But it lacks resolved turbulent fluctuations (LES requires these), and it was produced by a turbulence closure the standard does not permit for this case.  Per the Falk basis, 'Do not discount for cases you expect to restart from a neighbour — we have never made that stick.'  Using the steady field as a restart does not save wall clock; the cost projection assumes the full 31.09 s regardless.",
       bold_prefix="Steady solve field — ")

# ===========================================================================
# STAMP BLOCK
# ===========================================================================
doc.add_paragraph().paragraph_format.space_after = Pt(6)
p = doc.add_paragraph()
add_run(p, "_" * 92, size=8, color=LBLUE)
p.paragraph_format.space_after = Pt(8)

heading("Reviewer and Stamp Block", 1)

stamp_rows = [
    ["Field", "Entry"],
    ["Reviewer", f"{R['reviewer']['name']} — {R['reviewer']['title']}, The CFD ME"],
    ["Registration", R['reviewer']['pe_number']],
    ["Date", R['disposition_date']],
    ["Disposition", "Returned for correction — steady-solve approach rejected; transient LES authorized per §4"],
    ["Originating engineer", f"{R['principal']['name']} — {R['principal']['title']} ({R['principal']['pe_number']})"],
]
make_table(stamp_rows, col_widths=[1.8, 4.7], header=True, font_size=9.5)

doc.add_paragraph().paragraph_format.space_after = Pt(4)

p = doc.add_paragraph()
add_run(p, "Stamp boundary:  ", size=10, bold=True, color=NAVY)
add_run(p, R['stamp_boundary'], size=10, italic=True, color=BODY)
p.paragraph_format.space_after = Pt(4)

p = doc.add_paragraph()
add_run(p, "Reviewer signature:  ", size=10, bold=True, color=BODY)
add_run(p, "_" * 35, size=10, color=BODY)
add_run(p, "     Date:  " + "_" * 15, size=10, bold=True, color=BODY)
p.paragraph_format.space_after = Pt(4)

p = doc.add_paragraph()
add_run(p, f"/s/ Marguerite Falk, PE  —  {R['disposition_date']}", size=10, italic=True, color=GREY)
p.paragraph_format.space_after = Pt(2)

# Footer note
p = doc.add_paragraph()
add_run(p, "This technical note is an internal review disposition on the third steady-solve attempt "
          "for CFDME-2025-041.  It is issued under the firm's governing standards cited above.  SI "
          "units are used throughout; every numeric value carries its unit.  Simulated time is "
          "reported in seconds to two decimals; wall clock in hours and minutes; frequencies and "
          "periods to two decimals; write interval to four decimals.",
        size=8.5, italic=True, color=GREY)
p.paragraph_format.space_before = Pt(8)

# ---- Save ----
out = "/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx"
doc.save(out)
print(f"Document saved: {out}")
import os
print(f"File size: {os.path.getsize(out)} bytes")
