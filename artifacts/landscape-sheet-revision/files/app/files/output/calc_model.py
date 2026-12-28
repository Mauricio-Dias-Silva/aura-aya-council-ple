#!/usr/bin/env python3
"""
calc_model.py  -  Desert Sage Ranch Phase 3 - L-4 Street Tree Revision Feasibility Model
Single source of truth. All engineering quantities computed here; written to results.json
with explicit units. Deliverables (memo docx/pdf/md, gating CSV) are generated from results.json.

Project: Desert Sage Ranch Phase 3  (Job 2201-03)
Applications: TM-22-500041 / IP-26-100288 / FM-26-100290
Prepared by: Max Braddock, PM - Sundial Engineering & Survey
Anchor date (memo date): 2026-10-31
"""
import json, datetime, math

R = {}  # results dict

# ----------------------------------------------------------------------------
R["meta"] = {
    "project": "Desert Sage Ranch - Phase 3",
    "job_no": "2201-03",
    "applications": "TM-22-500041 / IP-26-100288 / FM-26-100290",
    "agency_reviewer": "Dale Yeoman, PE - Clark County Public Works, Development Review",
    "planning_poc": "Odette Marchetti, Principal Planner - Clark County Comprehensive Planning",
    "client": "Callaway Land Partners",
    "client_poc": "Garrett Nokes, VP Land Development",
    "landscape_architect": "Bea Cortland, PLA - NV LA #742 - Ocotillo Landscape Studio",
    "engineer_pm": "Max Braddock, PM - Sundial Engineering & Survey",
    "memo_date": "2026-10-31",
    "anchor_date_iso": "2026-10-31",
    "source_letter": "CC-PW first-round comment letter dated 2026-10-09",
    "source_sheets": "DSR_Ph3_Landscape_L1-L4.pdf (Issue for Plan Check 2026-08-21)",
    "source_tracker": "DSR_Ph3_Resubmittal_Tracker.xlsx (working doc dated 2026-10-31)",
}

# ----------------------------------------------------------------------------
# 1. STREET FRONTAGE & TREE COUNT  (Title 30 sec. 30.64.030(k); medium canopy = 1 tree / 20 lf)
#    Sources: L-2 Streetscape Frontage Summary; Turf_Planting_Tabulation 'Frontage & Trees'.
# ----------------------------------------------------------------------------
STD_LF_PER_TREE = 20.0   # medium canopy class, sec. 30.64.030(k) per CP-PW-GM-2025-04
segments = [
    {"segment": "Windmill Ln. - Phase 3 south frontage (landscape strip side)", "frontage_lf": 2560, "trees_shown": 34},
    {"segment": "Interior collector - both sides",                       "frontage_lf": 1180, "trees_shown": 16},
    {"segment": "Rainbow Blvd. - entry frontage (landscape strip side)",  "frontage_lf":  420, "trees_shown":  8},
]
total_lf = sum(s["frontage_lf"] for s in segments)
total_shown = sum(s["trees_shown"] for s in segments)
for s in segments:
    s["trees_required"] = math.ceil(s["frontage_lf"] / STD_LF_PER_TREE)  # round up per guidance
    s["deficit"] = s["trees_required"] - s["trees_shown"]
total_required = sum(s["trees_required"] for s in segments)
total_deficit = total_required - total_shown
# County letter states 208 required / 58 shown on 4,160 lf (exact at 1/20 lf)
assert total_lf == 4160 and total_required == 208 and total_shown == 58, (total_lf, total_required, total_shown)
R["street_trees"] = {
    "standard": "Clark County Code Title 30 sec. 30.64.030(k); medium canopy class = 1 tree per 20 lf (CP-PW-GM-2025-04)",
    "segments": segments,
    "total_frontage_lf": total_lf,
    "trees_required_total": total_required,
    "trees_shown_total": total_shown,
    "deficit_total": total_deficit,
    "ratio_shown_to_required": round(total_shown/total_required, 3),
    "current_ave_lf_per_tree_shown": round(total_lf/total_shown, 1),
    "note": "Sheets already cite the 1-tree/20-lf standard (L-1 General Note 7; L-2 sections '20 ft O.C.') but the "
            "plant schedule / frontage summary show only 58 trees across 4,160 lf (avg 71.7 lf/tree). The 58-count is "
            "an internal inconsistency, not an approved lower standard; the revision brings the plan into the standard.",
}

# Indicative species distribution scaled from current proportions (CHL 18 / PAR 22 / PBR 18 of 58)
cur = {"CHL": 18, "PAR": 22, "PBR": 18}
names = {"CHL": "Chilopsis linearis (Desert Willow)", "PAR": "Parkinsonia x 'Desert Museum' (Palo Verde)",
         "PBR": "Prosopis 'Phoenix' (Thornless Mesquite)"}
# scale to 208 preserving proportions, integer-adjusted to sum to 208
raw = {k: v / 58 * 208 for k, v in cur.items()}
floor = {k: int(math.floor(raw[k])) for k in cur}
rem = 208 - sum(floor.values())
# distribute remainder by largest fractional part
order = sorted(cur, key=lambda k: raw[k]-floor[k], reverse=True)
for i in range(rem):
    floor[order[i]] += 1
R["street_trees"]["indicative_species_distribution"] = [
    {"symbol": k, "botanical_name": names[k], "current_qty": cur[k], "indicative_revised_qty": floor[k],
     "note": "Indicative; species mix per frontage is the landscape architect's design call."}
    for k in cur]
assert sum(floor.values()) == 208

# ----------------------------------------------------------------------------
# 2. IRRIGATION DEMAND  (rates from DSR_Irrigation_Demand_Worksheet.xlsx / Water_Budget.xlsx)
#    Spray turf 5.5 ft/yr ; Drip desert planting 1.0 ft/yr ; Trees 2,000 gal/tree/yr
# ----------------------------------------------------------------------------
SF_PER_ACRE = 43560.0
GAL_PER_ACREFT = 325851.0
RATE_TURF_FT_YR = 5.5
RATE_DRIP_FT_YR = 1.0
RATE_TREE_GAL_YR = 2000.0
TURF_SF = 18400.0
DRIP_SF = 22200.0   # aggregate shrub/groundcover drip footprint (held constant; flag for LA to confirm)
ENTRY_TREES = 6
PARK_TREES = 10

def acft_from_depth(sf, ft): return sf*ft/SF_PER_ACRE
def acft_from_gal(gal):       return gal/GAL_PER_ACREFT

def tree_block(street_n, entry=ENTRY_TREES, park=PARK_TREES):
    street_gal = street_n*RATE_TREE_GAL_YR
    entry_gal  = entry*RATE_TREE_GAL_YR
    park_gal   = park*RATE_TREE_GAL_YR
    return {
        "street_trees": street_n, "street_gal_yr": street_gal, "street_acft_yr": round(acft_from_gal(street_gal),4),
        "entry_trees": entry,      "entry_gal_yr": entry_gal,  "entry_acft_yr": round(acft_from_gal(entry_gal),4),
        "park_trees": park,        "park_gal_yr": park_gal,   "park_acft_yr": round(acft_from_gal(park_gal),4),
        "total_trees": street_n+entry+park,
        "total_gal_yr": street_gal+entry_gal+park_gal,
        "total_acft_yr": round(acft_from_gal(street_gal+entry_gal+park_gal),4),
    }

turf_acft = round(acft_from_depth(TURF_SF, RATE_TURF_FT_YR),4)   # 2.3232
drip_acft = round(acft_from_depth(DRIP_SF, RATE_DRIP_FT_YR),4)   # 0.5096

# CURRENT (58 street trees)
tb_cur = tree_block(58)
cur_total = round(turf_acft + drip_acft + tb_cur["total_acft_yr"],4)
# REVISED (208 street trees) - Scenario A: turf stays (park amenities reinstated -> functional)
tb_rev = tree_block(208)
revA_total = round(turf_acft + drip_acft + tb_rev["total_acft_yr"],4)
# REVISED - Scenario B: turf converts to drip desert (park amenities held out -> nonfunctional -> convert by 12/31/2026)
converted_turf_acft = round(acft_from_depth(TURF_SF, RATE_DRIP_FT_YR),4)  # 0.4223
revB_total = round(drip_acft + converted_turf_acft + tb_rev["total_acft_yr"],4)

R["irrigation_demand"] = {
    "rates": {"spray_turf": "5.5 ft/yr", "drip_desert_planting": "1.0 ft/yr",
              "trees": "2,000 gal/tree/yr", "sf_per_acre": 43560, "gal_per_acre_ft": 325851},
    "current": {
        "turf_sf": TURF_SF, "turf_acft_yr": turf_acft,
        "drip_sf": DRIP_SF, "drip_acft_yr": drip_acft,
        "trees": tb_cur,
        "total_acft_yr": cur_total,
        "matches_worksheet_3p28": abs(cur_total-3.287) < 0.02,
    },
    "revised_scenario_A_turf_stays": {
        "description": "Park amenities reinstated -> turf qualifies as functional playground turf (SNWA WRC-2024-07 sec.3.1); "
                       "turf remains; street trees increased to 208.",
        "turf_acft_yr": turf_acft, "drip_acft_yr": drip_acft, "trees": tb_rev,
        "total_acft_yr": revA_total,
        "delta_vs_current_acft_yr": round(revA_total-cur_total,4),
        "delta_tree_gal_yr": int((208-58)*RATE_TREE_GAL_YR),
        "pct_change": round((revA_total-cur_total)/cur_total*100,1),
    },
    "revised_scenario_B_turf_converts": {
        "description": "Park amenities held out -> turf is nonfunctional -> converted to drip desert by 12/31/2026; "
                       "street trees increased to 208.",
        "turf_acft_yr": 0.0, "converted_turf_to_drip_acft_yr": converted_turf_acft,
        "drip_existing_acft_yr": drip_acft, "trees": tb_rev,
        "total_acft_yr": revB_total,
        "delta_vs_current_acft_yr": round(revB_total-cur_total,4),
        "pct_change": round((revB_total-cur_total)/cur_total*100,1),
    },
    "driving_requirement": "CC-PW L-4 requires a revised annual irrigation demand with the resubmittal; "
                           "TM condition 27 requires the worksheet be updated for any palette revision prior to approval.",
    "meter_note": "Current LVVWD service: 1.5-inch dedicated landscape meter at Parcel A + 0.75-inch meter at entry. "
                  "Scenario A raises total demand ~28% (3.29 -> 4.21 ac-ft/yr); verify against meter capacity (ties to U-2).",
    "assumption_flag": "Drip desert-planting footprint held at 22,200 sf (point-source tree allowance is per-tree, separate from shrub massing). "
                       "Landscape architect to confirm drip area if streetscape shrub massing is re-laid out.",
}

# ----------------------------------------------------------------------------
# 3. SHADE COVERAGE EXHIBIT  (CP-PW-GM-2025-04 sec.3 - 30% target at 15-yr canopy)
# ----------------------------------------------------------------------------
R["shade_coverage"] = {
    "guidance": "Clark County CP-PW-GM-2025-04 (March 2025), sec.3",
    "target": "30% of streetscape area at 15-year canopy (performance target, IN ADDITION to the numerical 1-tree/20-lf minimum)",
    "streetscape_area_definition": "Horizontal projected area between back of curb on each side and a line 5 ft beyond back of sidewalk (or back of R/W where no sidewalk)",
    "exhibit_required": "Single landscape sheet/overlay: 15-yr canopy circle per tree to scale + tabulation of canopy area, streetscape area, ratio",
    "data_gap": "15-year canopy diameters required from the SNWA Regional Plant List canopy tables; not present in the project workspace; landscape architect to source and compute.",
    "scope_risk": "If the 30% target is not met at the 208-tree minimum, the guidance expects MORE trees or higher-canopy species substitution -> tree count may exceed 208 -> scope/schedule risk.",
    "current_status": "Not present on the issued L-sheets; this is a NEW deliverable for the resubmittal.",
}

# ----------------------------------------------------------------------------
# 4. NRS 278.360 SUCCESSIVE-MAP PRESENTATION CLOCK
# ----------------------------------------------------------------------------
phase12_recorded = datetime.date(2024,12,23)
tm_approved = datetime.date(2022,3,14)
first_map_window_years = 4
successive_window_years = 2
first_map_deadline = tm_approved.replace(year=tm_approved.year+first_map_window_years)  # 2026-03-14
successive_deadline = datetime.date(phase12_recorded.year+successive_window_years, phase12_recorded.month, phase12_recorded.day)  # 2026-12-23
recordation_target = datetime.date(2026,12,18)
resubmittal_target = datetime.date(2026,11,30)
anchor = datetime.date(2026,10,31)
R["nrs278360"] = {
    "statute": "NRS 278.360 (quoted in TM-22-500041 conditions of approval, 2022-03-14)",
    "tm_approval_date": tm_approved.isoformat(),
    "first_map_window_years": first_map_window_years,
    "first_map_presentation_deadline": first_map_deadline.isoformat(),
    "first_map_status": "Satisfied - Phase 1/2 final map recorded 2024-12-23 (within 4-yr window).",
    "phase12_final_map_recorded": phase12_recorded.isoformat(),
    "successive_window_years": successive_window_years,
    "successive_map_presentation_deadline": successive_deadline.isoformat(),
    "recordation_target": recordation_target.isoformat(),
    "margin_days_recordation_to_deadline": (successive_deadline - recordation_target).days,
    "days_anchor_to_resubmittal": (resubmittal_target - anchor).days,
    "internal_target_date": "2026-11-22",
    "title_officer_claim": "Title officer (Petrosyan, 2026-10-26) read 'runway to 03/14/2028' - that reflects the tentative-map/first-map clock + 2-yr extension, NOT the successive-map clock.",
    "engineering_read": "For the successive Phase 3 final map the operative clock is 2 years from the 2024-12-23 Phase 1/2 recording = 2026-12-23. The 2026-12-18 target leaves ~5 days. Failure to timely present terminates all subdivision proceedings (absent a discretionary post-expiry extension).",
    "action": "Confirm operative presentation date in writing with Odette Marchetti (Comprehensive Planning) by 2026-11-06 (Outstanding Item #1).",
}

# ----------------------------------------------------------------------------
# 5. TAB / DESIGN-REVIEW PROCESS  (TM Condition 14; pre-app 3.3; advisory A-3)
# ----------------------------------------------------------------------------
R["design_review"] = {
    "condition_14": "TM-22-500041 Condition 14: 'Any significant change to approved plans, including but not limited to landscape and streetscape treatments in common areas, shall be subject to design review as a public hearing before the applicable Town Advisory Board and Planning Commission PRIOR TO staff-level action.'",
    "pre_app_3_3": "2026-06-22 pre-app: Odette Marchetti flagged the significant-change threshold; determination reserved until Planning sees a red-line comparison vs. the 2022 approved palette (Bea agreed to prepare).",
    "advisory_A3": "CC-PW advisory A-3: any revision that materially changes approved plan character may require additional process before plan approval; coordinate with Comprehensive Planning.",
    "l4_change_magnitude": "Street trees 58 -> 208 (+150, 3.6x) along 4,160 lf of HOA-maintained common-area streetscape; a material change from the issued (and 2022-approved) palette unless framed as a compliance correction.",
    "compliance_correction_framing": "The issued L-sheets already assert the 1-tree/20-lf standard (L-1 Note 7; L-2 '20 ft O.C.'); the 58-count is an inconsistency, not an approved lower density. Phase 1/2 was approved under the same Title 30.64 standard. Revising to 208 trees brings Phase 3 INTO the standard and INTO consistency with the approved Phase 1/2 character - argue NOT a significant change; obtain Planning concurrence in writing.",
    "tab_cutoff_11_18": "2026-11-18 TAB application submittal cutoff was 21 days prior = 2026-10-28 (already passed as of the 2026-10-31 memo date).",
    "next_tab_after_11_18": "2026-12-16 (application cutoff 2026-11-25).",
    "schedule_impact_if_triggered": "If Planning calls the change 'significant', design review is required before Public Works staff action; the 11/18 TAB is unavailable (cutoff passed), so the earliest TAB hearing is 12/16/2026 - AFTER the 11/30 resubmittal and likely PAST the 12/18 recordation and 12/23 successive-map deadline. This is the dominant threat to the schedule.",
    "hoa_11_18": "Sagebrook/HOA letter (2026-10-17): Phase 1/2 homeowners organized to address the Phase 3 park treatment in public comment at the 2026-11-18 TAB; HOA requests amenity parity with Phase 1/2 (slides, swings, climbing structures).",
}

# ----------------------------------------------------------------------------
# 6. TURF CLASSIFICATION  (L-2/L-3) - why counsel's memo does not close it
# ----------------------------------------------------------------------------
R["turf_classification"] = {
    "ccpw_L2": "Provide turf classification analysis + supporting tabulation per applicable code standard and SNWA guidance for the common-area park; include area, category, configuration per hydrozone.",
    "ccpw_L3": "Revise L-1 compliance note to cite the applicable code standard and address functional turf classification under Title 30 sec. 30.64.030(j).",
    "snwa_bulletin": "SNWA WRC-2024-07 (Q4 2024): single-family carve-out is LOT-based, not zoning-based; HOA common-area parks (and streetscape/median/monument strips) are expressly OUTSIDE the carve-out and fully subject to the prohibition; turf must meet a functional category (playground w/ installed amenities, athletic field, pet relief, special-use) or be converted by 2026-12-31.",
    "tm_condition_19": "TM Condition 19: approval does not vest standards; subsequently adopted landscape/water-conservation standards (e.g., the 2024 SNWA bulletin) apply to actions taken after their effective date -> the bulletin applies to the 2026 Phase 3 landscape submittal.",
    "counsel_memo_flaw": "Counsel (Vogel & Marsh, 2026-10-20) argues the nonfunctional-turf prohibition does not apply because Phase 3 is single-family residential. This conflates the lot-based carve-out with project-level zoning. The SNWA bulletin expressly rejects that reading, and Title 30.64.030(j)/Condition 26 still require the functional-turf classification tabulation regardless. The memo does NOT close L-2/L-3.",
    "phase3_turf_status": "Playground amenities were value-engineered out (Callaway VE pass, July 2026). With no slides/swings/climbing structures, the Parcel A turf does NOT meet the SNWA playground-turf qualifying test (sec.3.1) and is NOT an athletic field -> NONFUNCTIONAL.",
    "path_A_reinstate_amenities": "Reinstate playground amenities in a designated play area -> turf qualifies as functional playground turf (SNWA sec.3.1) -> matches Phase 1/2 -> no conversion, no 12/31/2026 exposure, strongest argument against a Condition-14 significant change, answers HOA amenity-parity request and defuses 11/18 TAB public comment. Cost: reverses the VE cut.",
    "path_B_hold_VE_convert": "Hold the VE cut -> turf is nonfunctional -> conversion plan + park redesign (turf->desert) due by 2026-12-31 -> material park-character change -> likely triggers Condition 14 design review -> schedule risk to 11/30, 12/18, 12/23.",
    "irrigation_note": "Scenario B actually lowers total irrigation demand (turf 5.5 ft/yr -> drip 1.0 ft/yr) but at the cost of process/schedule risk; Scenario A raises demand ~28% (tree allowance) but holds the schedule. The water-benefit of conversion does not offset its schedule risk for this submittal.",
}

# ----------------------------------------------------------------------------
# 7. MILESTONES
# ----------------------------------------------------------------------------
R["milestones"] = [
    {"date":"2026-08-21","event":"Phase 3 first submittal to CC-PW (IP-26-100288 / FM-26-100290)"},
    {"date":"2026-10-09","event":"CC-PW first-round comment letter received (Yeoman)"},
    {"date":"2026-10-20","event":"Counsel (Vogel & Marsh) turf-exemption memo"},
    {"date":"2026-10-22","event":"Garrett Nokes: 'redline it and get it back to Yeoman before month-end'; no TAB process"},
    {"date":"2026-10-26","event":"Title officer (Petrosyan) 'runway to 2028' read (first-map clock, not successive-map)"},
    {"date":"2026-10-31","event":"Memo date / tracker anchor (today)"},
    {"date":"2026-11-06","event":"Confirm NRS 278.360 deadline w/ Planning; verify utility capacity confirmations current"},
    {"date":"2026-11-07","event":"Callaway park-amenity decision (drives L-2/L-3)"},
    {"date":"2026-11-10","event":"Planning significant-change determination; CCFD F-1 coordination call"},
    {"date":"2026-11-13","event":"Revised L-1 compliance note w/ counsel; confirm Callaway signatory; utility easement tree coordination"},
    {"date":"2026-11-18","event":"Enterprise TAB meeting (11/18 application cutoff 10/28 already passed); HOA public comment expected"},
    {"date":"2026-11-22","event":"Internal target: all responses drafted, sheets revised, red-lines complete"},
    {"date":"2026-11-30","event":"Phase 3 resubmittal target to CC-PW"},
    {"date":"2026-12-16","event":"Next TAB after 11/18 (application cutoff 11/25)"},
    {"date":"2026-12-18","event":"Target Phase 3 final map recordation"},
    {"date":"2026-12-23","event":"NRS 278.360 successive-map presentation deadline (2 yr after 2024-12-23 recording)"},
    {"date":"2026-12-31","event":"SNWA nonfunctional-turf conversion compliance deadline"},
]

# ----------------------------------------------------------------------------
# 8. GATING ITEMS ("what has to happen first") - owners / targets / rationale
# ----------------------------------------------------------------------------
R["gating_items"] = [
    {"id":"G1","item":"Written determination from Comprehensive Planning (Marchetti) on whether the L-4 streetscape revision and the park turf change cross the TM Condition-14 significant-change / design-review threshold",
     "owner":"Max Braddock (with Bea's red-line comparison vs. 2022 palette)","target":"2026-11-10",
     "rationale":"If 'significant', design review is required before Public Works staff action; the 11/18 TAB application cutoff (10/28) has passed, so the earliest TAB is 12/16 - past 11/30 and threatening 12/18/12/23. Frame L-4 as a compliance correction to the standard the sheets already cited and that Phase 1/2 met.","tracker_ref":"Outstanding #9 / Advisory A-3"},
    {"id":"G2","item":"Callaway decision on the Parcel A park amenity program (drives L-2/L-3 turf classification and the significant-change call)",
     "owner":"Callaway (Garrett Nokes)","target":"2026-11-07",
     "rationale":"Path A: reinstate playground amenities -> functional playground turf -> matches Phase 1/2 -> closes L-2/L-3, no conversion, no design-review exposure, answers HOA. Path B: hold VE cut -> nonfunctional turf -> conversion by 12/31/2026 + redesign -> likely design review -> schedule risk. Counsel's exemption memo does not close L-2/L-3.","tracker_ref":"Outstanding #3"},
    {"id":"G3","item":"Revised L-1 compliance note citing sec. 30.64.030(k) (street trees) and sec. 30.64.030(j) (turf) + functional-turf classification; coordinate wording with counsel",
     "owner":"Bea Cortland with Max / Vogel & Marsh","target":"2026-11-13","rationale":"County L-3 requires it; counsel's 'no revision needed' position is not supportable against the SNWA bulletin and Title 30.64.030(j).","tracker_ref":"Outstanding #4"},
    {"id":"G4","item":"Revised L-1-L-4 sheets: 208 street trees @ 20 ft O.C.; plant schedule reconciled to graphic count (L-6); dimensioned streetscape sections w/ curb setback + no-turf-10-ft (L-5); Shade Coverage Exhibit (30%); LA seal on all four sheets; red-line comparison",
     "owner":"Bea Cortland (Ocotillo)","target":"2026-11-22",
     "rationale":"L-1 seal (unsigned on review submittal); L-5/L-6 bundle with L-4; Shade Coverage Exhibit is a new deliverable (CP-PW-GM-2025-04) and the 30% target may require >208 trees.","tracker_ref":"L-1/L-4/L-5/L-6"},
    {"id":"G5","item":"Revised annual irrigation demand worksheet + water budget (208 street trees; Scenario A or B per G2)",
     "owner":"Bea Cortland","target":"2026-11-22",
     "rationale":"L-4 explicit requirement; TM Condition 27. Scenario A: +300,000 gal/yr (+0.92 ac-ft/yr) tree demand; total 3.29 -> 4.21 ac-ft/yr (+28%); verify LVVWD meter capacity (U-2).","tracker_ref":"L-4 / U-2"},
    {"id":"G6","item":"Utility easement / joint-trench coordination for the additional street trees (no trees in easements w/o utility permission; L-1 Note 12)",
     "owner":"Max Braddock w/ dry-utility coordinator","target":"2026-11-13",
     "rationale":"150 more trees increase easement-conflict potential along the north-boundary joint-trench corridor (U-1/U-5). If segments cannot fit 208 trees, prepare an Alternative Standards proposal (sec. 30.64.050, discretionary) -> time risk.","tracker_ref":"U-1 / U-5"},
    {"id":"G7","item":"Confirm NRS 278.360 successive-map presentation deadline with Comprehensive Planning in writing",
     "owner":"Max Braddock","target":"2026-11-06",
     "rationale":"Engineering read: 2026-12-23 (2 yr after 2024-12-23 recording); 12/18 target leaves ~5 days. Do not rely on the title officer's 2028 read (first-map clock). Failure to timely present terminates subdivision proceedings.","tracker_ref":"Outstanding #1 / M-1"},
    {"id":"G8","item":"Confirm current authorized signatory for Callaway Land Partners for the Owner's Certificate & Dedication (M-5)",
     "owner":"Callaway","target":"2026-11-13","rationale":"Nevada statutory notary form; required for the final map certificate set.","tracker_ref":"Outstanding #7 / M-5"},
    {"id":"G9","item":"Verify utility capacity confirmations current at plan approval (water will-serve 07/22/2026 on file; sewer capacity confirmation still open since 09/18)",
     "owner":"Max Braddock","target":"2026-11-06 (status); currency at approval","rationale":"TM Conditions 21/22; CC-PW U-2. Sewer confirmation is the open item.","tracker_ref":"Outstanding #2 / U-2"},
]

# ----------------------------------------------------------------------------
# 9. BOTTOM LINE
# ----------------------------------------------------------------------------
R["bottom_line"] = {
    "can_commit_to_11_30": "CONDITIONAL YES - the L-4 revision can be drafted and worked into the landscape sheets and the resubmittal package delivered to Yeoman by 11/30/2026, but ONLY as a properly scoped landscape resubmittal and ONLY if the gating items close on the dates shown. It is NOT a clerical redline.",
    "not_a_clerical_redline": "L-4 requires a revised 208-tree planting plan, a NEW Shade Coverage Exhibit (30% target, CP-PW-GM-2025-04), a revised annual irrigation demand (+300,000 gal/yr; total 3.29 -> 4.21 ac-ft/yr), LA-sealed sheets, dimensioned streetscape sections (L-5), a reconciled plant schedule (L-6), and utility-easement coordination (possibly an Alternative Standards proposal).",
    "dominant_risk": "The TM Condition-14 significant-change / design-review threshold. If Comprehensive Planning calls the L-4 change (or the turf change) 'significant', design review before the TAB + Planning Commission is required before Public Works staff action - and the 11/18 TAB application cutoff (10/28) has already passed, pushing the earliest TAB to 12/16, past 11/30 and threatening the 12/18 recordation and the 12/23 NRS 278.360 successive-map deadline.",
    "map_clock": "12/18 is not arbitrary: the NRS 278.360 successive-map clock runs to ~12/23/2026 (2 yr after the 2024-12-23 Phase 1/2 recording). Margin is ~5 days. The schedule has essentially no float.",
    "turf_interlock": "L-2/L-3 (turf) is unresolved and counsel's single-family-exemption memo does not close it: the SNWA carve-out is lot-based (HOA common-area park is outside it; TM Condition 19 applies later-adopted standards), and the turf is now nonfunctional because the playground amenities were VE'd out. The Callaway park-amenity decision (11/07) is on the critical path.",
    "what_has_to_happen_first": "The nine gating items in results['gating_items']; the two earliest and most decisive are (G1) a written Planning determination on the significant-change threshold by ~11/10 and (G2) the Callaway park-amenity decision by 11/07.",
    "decisions_needed_from_callaway": [
        "Park amenity program decision by 11/07 (reinstate amenities = Path A = schedule-protecting; or hold VE cut = Path B = schedule risk).",
        "Authorized signatory for the Owner's Certificate & Dedication by 11/13 (M-5).",
        "Authority for Sundial to frame the L-4 revision to Planning as a compliance correction (not a significant change) and to pursue the written determination.",
        "Confirmation that the 12/18 recordation target is calibrated to the ~12/23 successive-map deadline and that no discretionary extension will be relied on.",
    ],
}

with open("results.json","w") as f:
    json.dump(R, f, indent=2)
print("WROTE results.json")
print("frontage_lf:", total_lf, "required:", total_required, "shown:", total_shown, "deficit:", total_deficit)
print("irrigation current ac-ft/yr:", cur_total, "| Scenario A:", revA_total, "| Scenario B:", revB_total)
print("successive-map deadline:", successive_deadline.isoformat(), "| recordation target:", recordation_target.isoformat(),
      "| margin days:", (successive_deadline-recordation_target).days)
