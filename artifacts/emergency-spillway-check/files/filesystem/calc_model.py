#!/usr/bin/env python3
"""
calc_model.py — Desert Sage Ranch Phase 3, Emergency Spillway (Sheet C-9) engineering model.
Single source of truth: computes every quantity used in the Callaway memo from the
project records and writes results.json with explicit units. No intermediate rounding.

Records keyed by short tag (cited in results.json):
  C9   = Sheet C-9, Detention Basin Details/Sections/Weir Details (DSR_Ph3_Improvement_Plans_C1-C9.pdf)
  C6   = Sheet C-6, Grading & Drainage Plan SW Quadrant (Detention Basin) (same plan set)
  C1   = Sheet C-1, Cover/General Notes (same plan set)
  MDS  = Master Drainage Study, Desert Sage Ranch, Rev 1 (02/2022), accepted CCRFCD 02/28/2022
  FCD  = CCRFCD Master Drainage Study Acceptance Letter, 02/28/2022
  P2C  = Clark County PW Phase 2 Plan Check Comments, 1st & 2nd round (09/28/2022 & 12/14/2022)
  P3C  = Clark County PW Phase 3 First-Round Plan Check Comments, 10/09/2026 (comment G-4)
  HGL  = Phase 3 Storm Drain HGL Worksheet (07/2026)
  HYD  = Phase 3 Hydrology Worksheet (sub-basins 3A-3D)
  PREL = Phase 3 Preliminary Detention Calc (internal working file, MRO, 09/25/2026)
  QAQC = Phase 3 Plan Set QA/QC Checklist (08/18/2026)
"""
import json, math

# ---------------------------------------------------------------------------
# 1. SHEET C-9 GEOMETRY / ELEVATIONS  (record: C9; corroborated by MDS App. D-2)
# ---------------------------------------------------------------------------
basin_bottom      = 2851.00  # ft NAVD88  (C9 storage table; MDS D-2)
wse_100           = 2857.91  # ft NAVD88  100-yr,24-hr WSEL  (C9; MDS D-2; HGL tailwater)
spillway_crest    = 2858.50  # ft NAVD88  emergency spillway weir crest (C9 detail; MDS D-2)
top_of_berm       = 2859.20  # ft NAVD88  (C9; C6 plan; MDS D-2)
apron_toe_grade   = 2853.00  # ft NAVD88  natural grade beyond berm at apron toe (C9 detail)

# Stage-storage (C9 storage summary table; matches MDS App. D-2)
stage_storage = {
    2851.00: 0.00,   # basin bottom
    2852.00: 0.71,
    2853.00: 1.49,
    2854.00: 2.34,
    2855.00: 3.26,
    2856.00: 4.26,
    2857.00: 5.34,
    2857.91: 6.40,   # 100-yr WSEL  (Phase 3 allocation)
    2858.50: 7.12,   # spillway crest  ("freeboard reserve")
    2859.20: 8.02,   # top of berm    ("structural volume")
}

# Spillway / weir geometry (C9 detail 4/C-9)
weir_length   = 20.0   # ft  (along berm)
weir_width    = 6.0    # ft  (direction of flow)  -> broad-crested
acb           = "12in x 18in articulated concrete block over geotextile filter fabric"
apron_dim     = (15.0, 20.0)   # ft x ft  (downstream apron)
apron_d50     = 12.0           # in  (grouted riprap D50)

# Outlet control (C9 detail 3/C-9; MDS D-2)
orifice_open  = (12.0, 18.0)        # in (height x width)
orifice_area  = (orifice_open[0]/12.0)*(orifice_open[1]/12.0)  # sf
orifice_invert = 2851.00            # ft
orifice_ctr    = orifice_invert + orifice_open[0]/24.0          # ft (center of opening)
outfall_rcp   = 30.0    # in  RCP to SW-corner shared outfall stub
outfall_stub_inv = 2850.75  # ft  (per Phase 2 as-builts, C6)

# Master study outflow rating (MDS App. D-2)  -- total outflow (orifice + outlet weir)
mds_outflow = {
    2851.00: 0.0,
    2853.00: 4.9,
    2855.00: 12.6,
    2857.00: 23.1,
    2857.91: 27.9,   # 100-yr peak outflow (Phase 3 share)
    2858.50: 41.5,   # at spillway crest (emergency spillway head = 0)
    2859.20: None,   # top of berm -- not tabulated in MDS
}

# ---------------------------------------------------------------------------
# 2. FREEBOARD CHECKS (accepted master study basis)
# ---------------------------------------------------------------------------
fb_wse_to_berm     = top_of_berm - wse_100            # 2859.20 - 2857.91
fb_crest_above_wse = spillway_crest - wse_100         # 2858.50 - 2857.91
fb_crest_below_berm = top_of_berm - spillway_crest    # 2859.20 - 2858.50
ccrfcd_min_fb      = 1.0    # ft  (CCRFCD min freeboard; codified as requirement in P2C G-3)
fb_meets_min       = fb_wse_to_berm >= ccrfcd_min_fb

# Sheet callout discrepancy (C9 detail vs arithmetic vs basin notes)
sheet_callout_crest_above_wse = 0.71   # ft -- AS PRINTED in C9 spillway detail callout (ERROR)
basin_notes_crest_above_wse   = 0.60   # ft -- AS PRINTED in C9 basin notes (rounded)
callout_error                  = sheet_callout_crest_above_wse - fb_crest_above_wse

# ---------------------------------------------------------------------------
# 3. EMERGENCY SPILLWAY (BROAD-CRESTED WEIR) CAPACITY
#    Q = Cw * L * H^(3/2),  H = head over crest, L = weir length
#    Available head to top of berm = fb_crest_below_berm = 0.70 ft
#    (capacity at incipient berm overtopping -- the spillway's max before berm failure)
# ---------------------------------------------------------------------------
g = 32.2  # ft/s^2
H_avail = fb_crest_below_berm                      # 0.70 ft
# Broad-crested weir coefficient Cw (US customary, Q[cfs]=Cw*L[ft]*H[ft]^1.5).
# Range 2.8-3.3; Cw=3.0 taken as the working (conservative) value for a 6-ft broad crest.
Cw_low, Cw_work, Cw_high = 2.8, 3.0, 3.3
def weir_q(Cw, L, H):
    return Cw * L * math.pow(H, 1.5)
Q_weir_low  = weir_q(Cw_low,  weir_length, H_avail)
Q_weir_work = weir_q(Cw_work, weir_length, H_avail)
Q_weir_high = weir_q(Cw_high, weir_length, H_avail)

# Independent orifice check at design WSE (Cd=0.6, sharp-edged plate) for cross-reference
Cd = 0.6
H_orif_wse = wse_100 - orifice_ctr
Q_orifice_wse = Cd * orifice_area * math.sqrt(2.0*g*H_orif_wse)   # orifice-only at 100-yr WSE

# ---------------------------------------------------------------------------
# 4. PRELIMINARY DETENTION CALC (PREL, 09/25/2026) vs ACCEPTED STUDY -- amendment triggers
# ---------------------------------------------------------------------------
prel = {
    "composite_tributary_ac": 66.5,     # 40.0 Phase 3 onsite + 26.5 offsite "from the north"
    "phase3_onsite_ac":       40.0,
    "offsite_reattributed_ac": 26.5,    # PREL re-attributes to Phase 3 basin
    "impervious_pct":          65,      # PREL
    "rainfall_100yr_6hr_in":   2.42,    # PREL (current atlas)
    "rainfall_100yr_24hr_in":  3.18,    # PREL (matches MDS)
    "required_storage_acft":  8.1,     # PREL max cumulative storage
    "release_cfs":             6.0,    # PREL phase-specific release
    "basin_footprint_top_ac":  2.0,
    "basin_total_depth_ft":    5.05,
    "basin_freeboard_ft":      1.0,
}
accepted = {
    "phase3_tributary_ac":     40.0,   # MDS Table 4-1 / Sec 3.3
    "offsite_ac_total":        38.0,   # MDS Sec 2.3 (routed to PHASE 1 basin, NOT Phase 3)
    "offsite_routed_to":       "Phase 1 basin (northern)",
    "impervious_pct":          42,     # MDS Table 4-1
    "rainfall_100yr_6hr_in":   2.38,   # MDS Sec 3.1
    "rainfall_100yr_24hr_in":  3.18,   # MDS Sec 3.1
    "allocated_storage_acft":  6.4,    # MDS Table 4-1
    "shared_outfall_cap_cfs":  78.0,   # MDS Sec 5.2 / FCD letter
    "phase3_peak_inflow_cfs":  88.4,   # MDS App C-2 (routed to basin)
    "phase3_peak_outflow_cfs": 27.9,   # MDS App D-1/D-2
    "basin_footprint_top_ac":  1.31,   # C6 plan (~293'x195')
    "basin_total_depth_ft":    top_of_berm - basin_bottom,  # 8.20 ft
}

# Storage deficit: PREL required vs C-9 basin capacity to berm top
basin_capacity_to_berm = stage_storage[top_of_berm]      # 8.02 ac-ft
storage_deficit = prel["required_storage_acft"] - basin_capacity_to_berm   # 8.1 - 8.02
basin_overtops_under_prel = storage_deficit > 0.0

# Implied 100-yr WSE under PREL hydrology (linear interpolation near top of storage table)
# 2,858.50 -> 7.12 ac-ft ; 2,859.20 -> 8.02 ac-ft  (0.90 ac-ft over 0.70 ft)
seg_low_e, seg_low_s = 2858.50, 7.12
seg_high_e, seg_high_s = 2859.20, 8.02
seg_rate = (seg_high_s - seg_low_s) / (seg_high_e - seg_low_e)   # ac-ft per ft
needed_above_crest = prel["required_storage_acft"] - seg_low_s   # 8.1 - 7.12
wse_under_prel = seg_low_e + needed_above_crest / seg_rate       # ft (if < berm top it's inside; here > berm top)
berm_overtop_depth = wse_under_prel - top_of_berm                # ft (positive => berm overtopped)

# Amendment-trigger deltas (FCD letter / MDS Sec 4.4 & 7.3)
delta_tributary   = prel["composite_tributary_ac"] - accepted["phase3_tributary_ac"]
delta_impervious  = prel["impervious_pct"] - accepted["impervious_pct"]
delta_storage     = prel["required_storage_acft"] - accepted["allocated_storage_acft"]
delta_rain6hr     = prel["rainfall_100yr_6hr_in"] - accepted["rainfall_100yr_6hr_in"]

# ---------------------------------------------------------------------------
# 5. OVERFLOW PATH (where it ends up) -- record: C9 detail + C6 plan
# ---------------------------------------------------------------------------
overflow_path = {
    "weir_crest_ft": spillway_crest,
    "apron": "15 ft x 20 ft grouted riprap, D50 = 12 in, weir toe to natural grade",
    "apron_toe_grade_ft": apron_toe_grade,
    "downstream_swale": "open swale within Common-Area Parcel 'E' (HOA-owned basin parcel)",
    "terminus": "Windmill Lane gutter line (south-boundary public street)",
    "bypasses_controlled_outfall": True,   # does NOT use the 30-in RCP / 78-cfs shared outfall
    "controlled_outfall": "30-in RCP at west-end outlet to SW-corner shared outfall stub (inv 2850.75 ft), Q100 <= 78 cfs to regional facility",
    "swale_detailed_on_C9": False,         # Section B-B/C-9 is the basin transverse section, not the spillway swale
    "erosion_std": "Clark County Standard Drawing SD-402 (riprap at spillway discharge point)",
}

# ---------------------------------------------------------------------------
# 6. PHASE 2 COMMENTS PRECEDENT (record: P2C)
# ---------------------------------------------------------------------------
p2_precedent = {
    "G2": "Detention basin outlet structure detail must reconcile (orifice dia + weir crest elev) with master drainage study table -- resolved Phase 2.",
    "G3": "100-yr WSEL and freeboard shown on plan; freeboard min 1.0 ft above design HGL and DIMENSIONED -- resolved Phase 2.",
    "phase3_C9_meets_G3_freeboard": fb_meets_min,   # 1.29 ft >= 1.0 ft, dimensioned
    "phase3_C9_reconciles_stage_storage_with_MDS_D2": True,  # 6.40 @ 2857.91; 7.12 @ 2858.50; 8.02 @ 2859.20 match
    "G4_is_new_bar": "Emergency-spillway SIZING (exceedance routing) not raised in Phase 2; new in Phase 3 G-4.",
}

# ---------------------------------------------------------------------------
# 7. ASSEMBLE results.json
# ---------------------------------------------------------------------------
R = {
  "project": {
    "name": "Desert Sage Ranch Phase 3",
    "job_no": "2201-03",
    "apps": "TM-22-500041 / IP-26-100288 / FM-26-100290",
    "sheet": "C-9 Detention Basin Details, Sections and Weir Details",
    "comment": "G-4 (CCPW Phase 3 First-Round Comments, 10/09/2026)",
    "memo_date": "2026-10-31",
    "memo_to": "Garrett Nokes, VP Land Development, Callaway Land Partners",
  },
  "records_cited": {
    "C9": "Sheet C-9, DSR_Ph3_Improvement_Plans_C1-C9.pdf",
    "C6": "Sheet C-6 (detention basin plan), same plan set",
    "C1": "Sheet C-1 (general notes), same plan set",
    "MDS": "Master Drainage Study, Rev 1 02/2022, accepted CCRFCD 02/28/2022",
    "FCD": "CCRFCD MDS Acceptance Letter, 02/28/2022",
    "P2C": "CCPW Phase 2 Plan Check Comments, 1st & 2nd round (09/28 & 12/14/2022)",
    "P3C": "CCPW Phase 3 First-Round Comments, 10/09/2026",
    "HGL": "Phase 3 Storm Drain HGL Worksheet, 07/2026",
    "HYD": "Phase 3 Hydrology Worksheet (sub-basins 3A-3D)",
    "PREL": "Phase 3 Preliminary Detention Calc (MRO internal working file, 09/25/2026)",
    "QAQC": "Phase 3 Plan Set QA/QC Checklist, 08/18/2026",
  },
  "freeboard": {
    "wse_100_ft_NAVD88": wse_100,
    "spillway_crest_ft_NAVD88": spillway_crest,
    "top_of_berm_ft_NAVD88": top_of_berm,
    "freeboard_wse_to_berm_ft": fb_wse_to_berm,
    "crest_above_wse_ft_exact": fb_crest_above_wse,
    "crest_above_wse_ft_sheet_callout": sheet_callout_crest_above_wse,
    "crest_above_wse_ft_basin_notes": basin_notes_crest_above_wse,
    "crest_below_berm_ft": fb_crest_below_berm,
    "ccrfcd_min_freeboard_ft": ccrfcd_min_fb,
    "meets_min_freeboard": fb_meets_min,
    "callout_error_ft": callout_error,
    "callout_error_note": "C9 spillway detail prints 0.71 ft; arithmetic is 0.59 ft; basin notes print 0.60 ft. 0.71 conflates the 0.72 ac-ft 'freeboard reserve' storage increment with the elevation difference. QAQC Tab 3 item 27 initialled crest as matching basin section, missing the discrepancy.",
    "source": "C9 storage table + detail + basin notes; MDS App. D-2; HGL tailwater/sensitivity; P2C G-3 (1.0 ft min, dimensioned)",
  },
  "basin_storage": {
    "units": "ac-ft, NAVD88 ft",
    "table": [{"elev_ft": k, "storage_acft": v} for k, v in stage_storage.items()],
    "at_100yr_wse_acft": stage_storage[wse_100],
    "at_spillway_crest_acft": stage_storage[spillway_crest],
    "at_top_of_berm_acft": stage_storage[top_of_berm],
    "phase3_allocation_acft": accepted["allocated_storage_acft"],
    "allocation_source": "MDS Table 4-1; FCD letter; C9 storage table & basin notes",
    "outflow_at_crest_cfs": mds_outflow[spillway_crest],
    "outflow_at_wse_cfs": mds_outflow[wse_100],
  },
  "spillway_capacity": {
    "weir_type": "broad-crested (6 ft crest width in flow direction > 2.5H at H=0.70 ft)",
    "weir_length_ft": weir_length,
    "weir_width_ft": weir_width,
    "available_head_to_berm_top_ft": H_avail,
    "equation": "Q = Cw * L * H^(3/2),  Q[cfs], L[ft], H[ft]",
    "Cw_low": Cw_low,  "Q_at_Cw_low_cfs": Q_weir_low,
    "Cw_working": Cw_work, "Q_at_Cw_working_cfs": Q_weir_work,
    "Cw_high": Cw_high, "Q_at_Cw_high_cfs": Q_weir_high,
    "orifice_area_sf": orifice_area,
    "orifice_only_at_wse_cfs": Q_orifice_wse,
    "design_discharge_documented": False,
    "note": "Spillway capacity at incipient berm overtopping (H=0.70 ft) is ~35 cfs (Cw=3.0). The spillway DESIGN discharge (exceedance-storm routing) is NOT documented on C-9 or in the accepted MDS (MDS routed only the 100-yr,24-hr, which peaks at WSE 2857.91, 0.59 ft below the crest, so the spillway is not engaged in the design event). C9 asserts a 'routing check under storm exceeding 100-yr,24-hr' but shows no value or calculation.",
    "source": "C9 detail 4/C-9; MDS App. D-2; HGL sensitivity note",
  },
  "amendment_triggers": {
    "fcd_letter_clause": "Changes to detention allocations, outfall allowance, or tributary area assumptions require a formal amendment and CCRFCD re-review before construction plan approval; incl. revision of phase tributary area, impervious cover, hydrologic methodology, storage-indication input, phase boundary, detention basin location, or outfall cap. No phase-level plan approved on an un-accepted departure.",
    "fcd_source": "FCD letter 02/28/2022; MDS Sec 4.4 & 7.3",
    "triggers": [
      {"item":"Tributary area", "accepted": accepted["phase3_tributary_ac"], "prelim": prel["composite_tributary_ac"], "delta_ac": delta_tributary, "note":"PREL re-attributes 26.5 ac offsite 'from the north' to the Phase 3 basin; MDS Sec 2.3 routes ~38 ac offsite to the PHASE 1 basin. C6 plan shows only local Phase 3 runoff (SB-7 4.40 ac, SB-8 3.95 ac) to the Phase 3 basin."},
      {"item":"Impervious cover", "accepted_pct": accepted["impervious_pct"], "prelim_pct": prel["impervious_pct"], "delta_pct": delta_impervious, "note":"MDS Table 4-1 = 42% for Phase 3; PREL = 65% (current criteria manual Table 5-3)."},
      {"item":"Storage-indication input", "accepted_acft": accepted["allocated_storage_acft"], "prelim_acft": prel["required_storage_acft"], "delta_acft": delta_storage, "note":"MDS allocation 6.4 ac-ft; PREL required 8.1 ac-ft."},
      {"item":"Rainfall depth (100-yr,6-hr)", "accepted_in": accepted["rainfall_100yr_6hr_in"], "prelim_in": prel["rainfall_100yr_6hr_in"], "delta_in": delta_rain6hr, "note":"MDS = 2.38 in (atlas at time of study); PREL = 2.42 in (current atlas). Hydrologic input change."},
      {"item":"Basin geometry/location", "accepted":"C9: ~293'x195' top (~1.31 ac), 8.20 ft deep (2851.00->2859.20)", "prelim":"2 ac footprint, 5.05 ft deep", "note":"Re-grading required if PREL adopted; 'detention basin location' is an amendment trigger."},
      {"item":"Phase-specific outfall discharge", "accepted":"NONE (shared outfall capped Q100<=78 cfs for full 140 ac; FCD letter prohibits phase-specific outfall discharge)", "prelim":"6.0 cfs phase-specific release", "note":"PREL's 6.0 cfs release violates FCD letter condition."},
    ],
    "basin_capacity_to_berm_top_acft": basin_capacity_to_berm,
    "prelim_required_acft": prel["required_storage_acft"],
    "storage_deficit_acft": storage_deficit,
    "basin_overtops_under_prel": basin_overtops_under_prel,
    "implied_wse_under_prel_ft_NAVD88": wse_under_prel,
    "berm_overtop_depth_ft": berm_overtop_depth,
    "conclusion": "YES -- revisions trigger a formal amendment. A defensible spillway sizing requires re-basing on the PREL hydrology (offsite tributary + 65% impervious + 8.1 ac-ft), which departs from the accepted MDS on six explicit amendment triggers; and the C9 basin (8.02 ac-ft to berm top) cannot contain the 8.1 ac-ft required, so the basin must be re-sized (allocation change). CCRFCD acceptance of an amendment must precede approval of the revised C-9.",
  },
  "overflow_path": overflow_path,
  "phase2_precedent": p2_precedent,
  "dispositions": {
    "Q1_can_answer_G4_with_sheet_today": {
      "answer": "NO",
      "rationale": "C9 shows freeboard dimensions (1.29 ft to berm; crest 0.59 ft above WSE) and apron geometry (15'x20' grouted riprap, D50=12 in, to grade 2853.00 ft) and erosion-protection materials (ACB + grouted riprap per SD-402), but it does NOT contain the SIZING CALCULATIONS G-4 requires: no spillway design discharge, no broad-crested weir rating, no head-over-crest computation, no apron exit-velocity/D50 stability check, and no dimensioned spillway SECTION (only a callout list). The freeboard callout is also internally inconsistent (0.71 ft printed vs 0.59 ft arithmetic vs 0.60 ft basin notes). G-4 cannot be closed on the sheet as drawn; C-9 must be revised."
    },
    "Q2_revisions_trigger_amendment": {
      "answer": "YES",
      "rationale": "See amendment_triggers.conclusion."
    },
    "Q3_spillway_detail_and_basin_notes": {
      "answer": "Detail 4/C-9: broad-crested weir over compacted fill on the EAST berm; crest 2858.50 ft (0.59 ft above the 100-yr WSE 2857.91 ft; 0.70 ft below top of berm 2859.20 ft); L=20 ft, width=6 ft; surface 12x18-in ACB over geotextile; downstream apron 15'x20' grouted riprap D50=12 in to natural grade 2853.00 ft. Basin notes: basin sized to 6.4 ac-ft between bottom (2851.00) and WSE (2857.91), keyed to MDS Table 4-1 / accepted 02/28/2022; freeboard 1.29 ft (>= CCRFCD 1.0 ft min); spillway crest 0.60 ft above WSE (notes) / 0.70 ft below berm; basin bottom graded 0.5% to outlet; no standing water within 72 h; orifice sized to keep shared outfall <= 78 cfs; HOA-owned/maintained in Parcel E. NOTE: detail callout '0.71 ft' is erroneous (arithmetic 0.59 ft).",
    },
    "Q4_where_overflow_ends_up": {
      "answer": "Over the east-berm weir crest (2858.50 ft), down the 15'x20' grouted-riprap apron (D50=12 in) to natural grade 2853.00 ft beyond the berm, then into a downstream open swale within Common-Area Parcel 'E' (HOA basin parcel), terminating at the WINDMILL LANE gutter line (south-boundary public street). This emergency path BYPASSES the controlled outfall (30-in RCP at the west-end outlet to the SW-corner shared outfall stub, capped Q100<=78 cfs to the regional facility). The downstream swale is NOT detailed/sized on C-9 (Section B-B is the basin transverse section, not the spillway swale) and no drainage easement is shown -- a gap that contributes to G-4.",
    },
    "does_spillway_hold_up": {
      "design_event_accepted": "YES for the 100-yr,24-hr event on the accepted MDS: routed WSE 2857.91 ft is 0.59 ft below the spillway crest and 1.29 ft below the berm top, so the spillway is NOT engaged in the design event and 1.29 ft >= CCRFCD 1.0 ft min freeboard. Storm-drain HGL is robust (sensitivity at crest TW raises HGL <=0.4 ft at S-14, freeboard >=0.5 ft).",
      "exceedance_safety": "UNVERIFIED -- the spillway's intended function is exceedance overflow; its design discharge and the routing that establishes it are absent from C-9 and the accepted MDS. Independent broad-crested weir check gives ~35 cfs (Cw=3.0) at incipient berm overtopping (H=0.70 ft).",
      "under_prel_hydrology": "NO -- PREL requires 8.1 ac-ft > 8.02 ac-ft basin capacity to berm top; implied 100-yr WSE ~2859.26 ft overtops the berm by ~0.06 ft, and the spillway would be engaged in the DESIGN event (it should engage only in exceedance). The basin as drawn fails under the engineer's own revised hydrology.",
    }
  }
}

with open("/filesystem/results.json", "w") as f:
    json.dump(R, f, indent=2)

# Console summary of governing numbers (full precision)
print("FREEBOARD")
print("  freeboard WSE->berm     =", fb_wse_to_berm, "ft  (min 1.0 ft)  meets:", fb_meets_min)
print("  crest above WSE (exact) =", fb_crest_above_wse, "ft")
print("  crest above WSE (sheet) =", sheet_callout_crest_above_wse, "ft  ERROR:", callout_error, "ft")
print("  crest below berm        =", fb_crest_below_berm, "ft")
print("STORAGE (ac-ft)")
print("  @ WSE 2857.91           =", stage_storage[wse_100])
print("  @ crest 2858.50         =", stage_storage[spillway_crest])
print("  @ berm top 2859.20      =", stage_storage[top_of_berm])
print("SPILLWAY WEIR (H=0.70 ft, L=20 ft)")
print("  Cw=2.8 ->", Q_weir_low, "cfs ; Cw=3.0 ->", Q_weir_work, "cfs ; Cw=3.3 ->", Q_weir_high, "cfs")
print("  orifice-only @ WSE      =", Q_orifice_wse, "cfs (orifice area", orifice_area, "sf)")
print("MDS outflow @ crest       =", mds_outflow[spillway_crest], "cfs  ; @ WSE =", mds_outflow[wse_100], "cfs")
print("PREL vs ACCEPTED")
print("  tributary 40.0 ->", prel["composite_tributary_ac"], "ac (delta", delta_tributary, "ac)")
print("  impervious 42 ->", prel["impervious_pct"], "% (delta", delta_impervious, "%)")
print("  storage 6.4 ->", prel["required_storage_acft"], "ac-ft (delta", delta_storage, "ac-ft)")
print("  rain6hr 2.38 ->", prel["rainfall_100yr_6hr_in"], "in (delta", delta_rain6hr, "in)")
print("  basin capacity to berm  =", basin_capacity_to_berm, "ac-ft ; deficit =", storage_deficit, "ac-ft ; overtops:", basin_overtops_under_prel)
print("  implied WSE under PREL  =", wse_under_prel, "ft ; berm overtop depth =", berm_overtop_depth, "ft")
print("WROTE /filesystem/results.json")
