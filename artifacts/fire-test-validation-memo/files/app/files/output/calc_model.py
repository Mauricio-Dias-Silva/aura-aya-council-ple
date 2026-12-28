#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
calc_model.py  —  CFDME-2025-041 Ocotillo WUI, E119 companion-simulation validation
Single source of truth: computes EVERY engineering quantity in this file and writes
results.json. All deliverables are generated from results.json, never transcribed.

Governing procedure: CFDME-QA-VAL-002 (Validation Procedure rev 2), effective 05/01/2025.
"""
import csv, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = "/app/files/Projects/CFDME-2025-041_Ocotillo_WUI"
OUT  = os.path.join(HERE, "results.json")

# ---------------------------------------------------------------------------
# 0. Constants from the test report of record (Red Butte RBFMT-25-0918) and
#    ASTM E119 thermal-transmission criteria (restated in Validation Proc. sec 7).
# ---------------------------------------------------------------------------
AMBIENT_C   = 21.0                       # initial ambient, RBFMT-25-0918 sec 3.4
RISE_AVG_C  = 139.0                      # 250 degF rise -> nine-TC average criterion
RISE_SP_C   = 181.0                      # 325 degF rise -> single-point criterion
ABS_AVG_C   = AMBIENT_C + RISE_AVG_C     # 160.0 degC absolute at crossing
ABS_SP_C    = AMBIENT_C + RISE_SP_C      # 202.0 degc absolute at crossing
TWO_HOUR_RUNG_MIN = 120                  # ASTM E119 standard rung: 2-hour = 120 min
ONE_HOUR_RUNG_MIN = 60

# ---------------------------------------------------------------------------
# 1. Read the companion simulation output (the run, as it stands).
# ---------------------------------------------------------------------------
sim = {"t": [], "T_exposed": [], "T_cavity": [], "T_tie": [],
       "T_unexposed_avg": [], "T_unexposed_max": []}
with open(os.path.join(PROJ, "Validation/E119_companion_sim_results.csv")) as f:
    lines = [ln for ln in f if not ln.lstrip().startswith("#") and ln.strip()]
hdr = [h.strip() for h in lines[0].split(",")]
for ln in lines[1:]:
    parts = [p.strip() for p in ln.split(",")]
    rec = dict(zip(hdr, parts))
    sim["t"].append(float(rec["time_min"]))
    sim["T_exposed"].append(float(rec["T_exposed_C"]))
    sim["T_cavity"].append(float(rec["T_cavity_C"]))
    sim["T_tie"].append(float(rec["T_tie_C"]))
    sim["T_unexposed_avg"].append(float(rec["T_unexposed_avg_C"]))
    sim["T_unexposed_max"].append(float(rec["T_unexposed_max_C"]))

def crossing_time(times, vals, target):
    """Linear-interpolate the first up-crossing of `target` by `vals` vs `times`.
    Returns (cross_time, idx_low). None if never crossed."""
    for i in range(1, len(times)):
        if vals[i-1] < target <= vals[i]:
            f = (target - vals[i-1]) / (vals[i] - vals[i-1])
            return times[i-1] + f * (times[i] - times[i-1]), i
    return None, None

def interp(times, vals, t):
    """Linear interpolation of vals at time t."""
    if t <= times[0]: return vals[0]
    if t >= times[-1]: return vals[-1]
    for i in range(1, len(times)):
        if times[i-1] <= t <= times[i]:
            f = (t - times[i-1]) / (times[i] - times[i-1])
            return vals[i-1] + f * (vals[i] - vals[i-1])
    return vals[-1]

# ---------------------------------------------------------------------------
# 2. RUN (simulation) crossing times — the simulation prediction S and the
#    average-criterion crossing (for the separation comparison).
# ---------------------------------------------------------------------------
sp_cross, _  = crossing_time(sim["t"], sim["T_unexposed_max"], ABS_SP_C)
avg_cross, _ = crossing_time(sim["t"], sim["T_unexposed_avg"], ABS_AVG_C)

S_min          = sp_cross                      # governing (single-point) prediction
S_avg_min      = avg_cross                      # average-criterion crossing in the run
run_sep_min    = S_avg_min - S_min              # separation between the two criteria in the run

# Nine-point mean RISE at the run's governance instant (single-point crossing).
mean_abs_at_gov = interp(sim["t"], sim["T_unexposed_avg"], S_min)
mean_rise_at_gov_run = mean_abs_at_gov - AMBIENT_C
gov_point_above_mean_run = RISE_SP_C - mean_rise_at_gov_run   # both are rises; degC

# ---------------------------------------------------------------------------
# 3. TEST (experiment of record) values — Red Butte RBFMT-25-0918.
#    D = certified single-point (governing) endurance = 118 min.
# ---------------------------------------------------------------------------
D_min             = 118.0          # reported endurance, sec 5.3 / 6
D_avg_min         = 163.0          # average criterion reached, sec 5.1
test_sep_min      = D_avg_min - D_min             # 163 - 118 = 45 min
mean_rise_at_gov_test = 96.0        # sec 5.2: "nine-TC mean rise stood at ~96 degC"
gov_point_above_mean_test = RISE_SP_C - mean_rise_at_gov_test   # 181 - 96 = 85 degC

# ---------------------------------------------------------------------------
# 4. Bianca Rennert's client-amended figure (rejected as D per Validation Proc. sec 6).
# ---------------------------------------------------------------------------
D_revised_min = 129.0              # burn_data_original_vs_revised.csv, revised_min
# If substantiated, the revised single-point endurance governs at 129 min >= 120 min rung.
rating_if_substantiated = "2-hour (120 min rung cleared by 9 min)" if D_revised_min >= TWO_HOUR_RUNG_MIN else "1-hour"
shortfall_current_min = TWO_HOUR_RUNG_MIN - D_min   # 120 - 118 = 2 min short of 2-hour

# ---------------------------------------------------------------------------
# 5. Validation rollup per CFDME-QA-VAL-002 sec 3-5.
#    E = S - D ; acceptance |E| <= 10% of D ; u_val = RSS(u_num,u_inp,u_exp).
# ---------------------------------------------------------------------------
E_min                = S_min - D_min                 # +13 min (over-predicts endurance)
abs_E                = abs(E_min)
acceptance_min       = 0.10 * D_min                  # 11.8 min
criterion_met       = abs_E <= acceptance_min
u_num, u_inp, u_exp  = 4.0, 6.0, 5.0                 # default class values, sec 4
u_val_exact          = math.sqrt(u_num**2 + u_inp**2 + u_exp**2)  # sqrt(77) = 8.775
u_val_min            = round(u_val_exact)            # 9 min (whole minutes, sec 4)
within_uncertainty   = abs_E <= u_val_min
E_resolved_as_model_error = abs_E > u_val_min
sign_direction       = ("over-predicts endurance (non-conservative for fire resistance)"
                        if E_min > 0 else "under-predicts endurance")
# Largest prediction that would clear the acceptance criterion (primary, 10% of D):
largest_pred_clear_min = D_min + acceptance_min      # 118 + 11.8 = 129.8 min
miss_by_min            = S_min - largest_pred_clear_min   # how far the run exceeds the limit
# Largest prediction clearing BOTH primary criterion and u_val secondary test:
largest_pred_clear_both_min = D_min + u_val_min       # 118 + 9 = 127 min

# ---------------------------------------------------------------------------
# 6. Geometry cross-check: run geometry (revC) vs certified as-tested geometry.
#    Source: OAS-WUI-01_revC.FCStd property values; Ironwood cert sec 1.2;
#    Red Butte report sec 2; Phase 1 report sec 3.4-3.5.
# ---------------------------------------------------------------------------
revC = {"leaf_each_mm": 50.0, "cavity_mm": 205.0, "overall_mm": 305.0,
        "tie_gauge": "9-gauge", "tie_dia_mm": 3.8, "tie_vert_spacing_mm": 600.0,
        "tie_embed_mm": 25.0, "tie_type": "galvanized truss (triangular zigzag)",
        "aggregate": "siliceous", "cavity_contents": "open air (no fill/membrane)",
        "config": "non-load-bearing", "drawing_id": "OAS-WA-305mm-DW"}
certified = {"leaf_each_mm": 50.0, "cavity_mm": 205.0, "overall_mm": 305.0,
             "tie_gauge": "9-gauge", "tie_dia_mm": 3.8, "tie_vert_spacing_mm": 600.0,
             "tie_embed_mm": 25.0, "tie_type": "galvanized truss (triangular zigzag)",
             "aggregate": "siliceous", "cavity_contents": "open air (no fill/membrane)",
             "config": "non-load-bearing"}
geom_keys = ["leaf_each_mm","cavity_mm","overall_mm","tie_dia_mm","tie_vert_spacing_mm",
             "tie_embed_mm","aggregate","cavity_contents","config"]
geom_match = all(revC[k] == certified[k] for k in geom_keys)
revD = {"added": "continuous hollow parapet, 610 mm (total height 3355 mm), "
                  "50 mm coping cap, 25 mm drip overhang",
        "transmitted": "2025-10-09 16:12 -0700 (Buckhalter email)",
        "meshed": False, "certified": False, "in_run": False}

# ---------------------------------------------------------------------------
# 7. Rework status (has any E119 companion rework started?).
# ---------------------------------------------------------------------------
rework_started = False     # no revised companion sim, no audit, no CO; sec 7 still a stub
rework_where = ("absolute-timing parameters of the E119 companion conjugate-thermal "
                "model: printed-concrete temperature-dependent conductivity/density/"
                "specific heat (material-property review), furnace-side heat-flux "
                "application and ambient-side convective/radiative loss "
                "(boundary-condition audit), and leaf/cavity/tie geometric "
                "idealization (geometric-idealization audit) -- NOT the tie-bridge "
                "mechanism, which the separation and spread comparisons show is captured")

# ---------------------------------------------------------------------------
# 8. Assemble results.json (single source of truth).
# ---------------------------------------------------------------------------
R = {
 "metadata": {
   "project": "CFDME-2025-041 Ocotillo WUI Wildfire, Phase 1",
   "client": "Ocotillo Additive Structures",
   "memo_subject": "E119 Companion-Simulation Validation (launch materials) — Section 7",
   "author": "Gordon Selby, PE — AZ PE #48213 (Owner & Principal Engineer, The CFD ME)",
   "reviewer": "Marguerite Falk, PE — AZ PE #42798 (Technical Director & Reviewing Engineer)",
   "date": "2025-10-10",
   "file_server_date": "2025-10-10",
   "procedure": "CFDME-QA-VAL-002 Validation Procedure rev 2 (eff. 05/01/2025)",
   "run_of_record": "Validation/E119_companion_sim_results.csv (OAS-WUI-01_revC)",
   "test_of_record": "Red Butte RBFMT-25-0918 (test 09/24/2025, issued 09/24/2025)",
   "certification_of_record": "Ironwood IWFPE-CERT-25-0374 (09/29/2025, M. Kettering PE AZ #45106)",
   "client_transmittal": "Bianca Rennert email 2025-10-09 11:42 + burn_data_original_vs_revised.csv"
 },
 "criteria": {
   "ambient_C": AMBIENT_C,
   "average_rise_limit_C": RISE_AVG_C, "average_rise_limit_F": 250,
   "single_point_rise_limit_C": RISE_SP_C, "single_point_rise_limit_F": 325,
   "average_abs_crossing_C": ABS_AVG_C,
   "single_point_abs_crossing_C": ABS_SP_C,
   "note": "Earlier of the two thermal-transmission criteria governs (ASTM E119)."
 },
 "test": {
   "report": "RBFMT-25-0918",
   "D_governing_min": D_min,
   "D_criterion": "single-point rise 181 degC (325 degF) above 21 degC ambient",
   "D_governing_TC": "TC-6 (positioned over a horizontal 3.8 mm truss-type steel tie course)",
   "D_avg_crossing_min": D_avg_min,
   "separation_criteria_min": test_sep_min,
   "mean_rise_at_governance_C": mean_rise_at_gov_test,
   "governing_point_rise_at_governance_C": RISE_SP_C,
   "governing_point_above_mean_C": gov_point_above_mean_test
 },
 "run": {
   "csv": "E119_companion_sim_results.csv",
   "geometry": "OAS-WUI-01_revC",
   "S_governing_min": round(S_min, 4),
   "S_criterion": "T_unexposed_max reaches 181 degC rise (202 degC absolute) — single-point analog",
   "S_avg_crossing_min": round(S_avg_min, 4),
   "separation_criteria_min": round(run_sep_min, 4),
   "mean_rise_at_governance_C": round(mean_rise_at_gov_run, 4),
   "governing_point_rise_at_governance_C": RISE_SP_C,
   "governing_point_above_mean_C": round(gov_point_above_mean_run, 4)
 },
 "validation": {
   "E_min": round(E_min, 4),
   "E_sign": ("+" if E_min > 0 else "") + f"{E_min:.1f} min",
   "sign_direction": sign_direction,
   "acceptance_criterion_text": "|E| <= 10% of D",
   "acceptance_criterion_min": round(acceptance_min, 4),
   "acceptance_band_min": [round(D_min-acceptance_min,4), round(D_min+acceptance_min,4)],
   "abs_E_min": round(abs_E, 4),
   "criterion_met": bool(criterion_met),
   "u_num_min": u_num, "u_inp_min": u_inp, "u_exp_min": u_exp,
   "u_val_exact_min": round(u_val_exact, 6),
   "u_val_min": u_val_min,
   "within_uncertainty": bool(within_uncertainty),
   "resolved_as_model_error": bool(E_resolved_as_model_error),
   "largest_prediction_clearing_criterion_min": round(largest_pred_clear_min, 4),
   "miss_by_min": round(miss_by_min, 4),
   "largest_prediction_clearing_both_min": round(largest_pred_clear_both_min, 4),
   "stub_prediction_min": 131,
   "stub_prediction_stands_as_simulation_output": True,
   "validation_claim_stands": False,
   "disposition": "Not validated. |E| = 13 min exceeds the 10%-of-D criterion "
                 "(11.8 min) and exceeds u_val (9 min); resolved as a model error."
 },
 "bianca_figure": {
   "revised_min": D_revised_min,
   "adopted_as_D": False,
   "disposition": "Rejected as D per Validation Procedure sec 6. No reissued Red Butte "
                  "report (no -R1 amendment), no calibration certificate authorizing "
                  "the TC-6 correction, no statement that the revised value supersedes "
                  "the original. Client transmittal recorded; original value (118 min) stands.",
   "if_substantiated_rating": rating_if_substantiated,
   "if_substantiated_basis": f"Revised single-point endurance {D_revised_min:.0f} min >= "
                             f"2-hour rung ({TWO_HOUR_RUNG_MIN} min), clearing it by "
                             f"{D_revised_min-TWO_HOUR_RUNG_MIN:.0f} min.",
   "who_may_act": "Red Butte (testing lab of record) must reissue the test report "
                  "(RBFMT-25-0918-R1); Ironwood Fire Protection Engineering "
                  "(Marla Kettering, PE, AZ PE #45106) must issue a new certification. "
                  "No other party (Ocotillo, Bianca, The CFD ME) may certify or restate.",
   "commercial_note": "129 min is the value that (a) makes the validation pass "
                      "(|E|=2 min vs criterion) and (b) lifts the rating to 2-hour; "
                      "both motivations are commercial, not metrological."
 },
 "rating": {
   "current": "1-hour (60 min)",
   "current_basis": "Measured 118 min > 60 min rung; 118 min < 120 min (2-hour) by "
                    f"{shortfall_current_min:.0f} min, so certified at 1-hour.",
   "two_hour_rung_min": TWO_HOUR_RUNG_MIN,
   "shortfall_current_min": shortfall_current_min
 },
 "geometry_crosscheck": {
   "run_geometry": "OAS-WUI-01_revC",
   "certified_geometry": "as-tested geometry per Ironwood sec 1.2 / Red Butte sec 2",
   "revC": revC, "certified": certified, "match": bool(geom_match),
   "evidence": ["Companion-sim CSV header names OAS-WUI-01_revC",
                "revC FCStd property values: 50/205/50 mm, 3.8 mm ties, 600 mm o.c., 25 mm embed",
                "Phase 1 report sec 3.4-3.5 documents revC geometry = certified geometry",
                "Drawing OAS-WA-305mm-DW = same assembly as revC (report sec 3.5)",
                "snappyHexMesh log: revC meshed 10/09 07:14 MST, geometry received 10/08 16:42"],
   "revD": revD,
   "conclusion": "The assembly in the run (revC) IS the one the certification covers. "
                  "revD (parapet) is a later geometry, not meshed, not certified, not in the run."
 },
 "wildfire_gap": {
   "establishes": [
     "The companion thermal model reproduces the governing MECHANISM qualitatively: "
     "single-point criterion over the steel-tie course governs (not the average).",
     f"Separation between the two criteria is matched: test {test_sep_min:.0f} min, "
     f"run {run_sep_min:.0f} min (to nearest minute).",
     f"Single-point-to-mean spread at governance is close: test "
     f"{gov_point_above_mean_test:.0f} degC, run {gov_point_above_mean_run:.0f} degC."
   ],
   "does_not_establish": [
     "Any wildfire (WUI) survival or performance figure (E119 is a post-flashover "
     "compartment-fire curve, not a WUI exposure).",
     "Model fidelity against E119: the validation FAILS (|E|=13 min > 11.8 min criterion, "
     "> 9 min u_val; model error).",
     "A wildfire survival time by algebraic manipulation of an E119 result."
   ],
   "to_close_gap": [
     "1. Resolve the E119 model error (rework per 'rework_where') until |E| <= 10% of D and <= u_val.",
     "2. A wildfire-phase physical test under WUI-relevant exposure (radiant+convective flux, "
     "wind-driven flame tilt, firebrand) with measured unexposed-face/tie response "
     "(Red Butte confirmatory wildfire window scheduled 10/27/2025).",
     "3. A wildfire CFD simulation that actually represents wildfire physics (combustion, "
     "radiation, conjugate heat transfer, firefront advance) -- the archived Phase 1 case "
     "setup (aero-derived, no radiation/combustion/CHT) must be reconciled with the "
     "fireFoam/EDC/fvDOM configuration first.",
     "4. A validation rollup in the SAME form: E = S - D with u_val (RSS) vs |E| <= 10% of D, "
     "secondary |E| vs u_val, sign retained, S/D/E/u_val on one line with units+citations, not yes/no.",
     "5. Validation section states (i) what the test validates, (ii) what it does not, "
     "(iii) what additional evidence closes the gap (Validation Proc. sec 7)."
   ],
   "future_comparison_form": "E = S - D, u_val = RSS(u_num,u_inp,u_exp), acceptance |E| <= 10% of D, "
                              "secondary |E| vs u_val, sign retained, S/D/E/u_val with units and "
                              "citations on one line; no yes/no, no descriptive substitutes."
 },
 "rework": {
   "started": rework_started,
   "where": rework_where,
   "evidence_no_rework": ["Section 7 of Phase 1 report rev B is still a stub",
                          "No revised companion-sim output on the file server",
                          "No material-property / boundary / geometric audit on file",
                          "No change order for E119 companion rework (CO-001, CO-002 are unrelated)"]
 },
 "rest_of_phase1": [
   "Section 7 (validation) and Section 8 (conclusions) of the Phase 1 report are stubs; "
   "this memo supplies the Section 7 content, which is a non-validation (model error).",
   "The wildfire LES production runs (six SOW sec 3.1 cases, Sprint 2, ~10/20) use the same "
   "through-wall thermal treatment as the E119 companion sim; a model that over-predicts "
   "E119 endurance by 13 min will over-predict wildfire time-to-critical-temperature the "
   "same way (non-conservative).",
   "Archived wildfire case setup (aero-derived; no radiation/combustion/CHT) must be "
   "reconciled with the fireFoam/EDC/fvDOM configuration in the three-grid study before "
   "wildfire thermal predictions are credible (checklist items 3, 4, 5).",
   "Confirmatory Red Butte wildfire window (10/27/2025) is the wildfire-phase validation "
   "reference; no wildfire performance claim is supportable until it produces data + a rollup.",
   "Geometry revD (parapet) is not covered by the run or the certification; if adopted, it "
   "must be re-meshed, re-run, and re-certified (Red Butte re-test + Ironwood re-cert).",
   "E119 rework will consume engineer hours / HPC against a tight Phase 1 margin "
   "(contingency and reviewer commission currently unspent); the November launch date is at risk."
 ],
 "checklist": {
   "document": "CFDME-2025-041_peer_review_checklist.docx",
   "closed_by_memo": [6],
   "also_resolvable_by_memo": [7],
   "remain_open": [2, 3, 4, 5, 9, 10],
   "item6_note": "Validation now reported as E = +13 min, u_val = +/-9 min against |E| <= 11.8 min "
                 "(10% of D=118), with secondary |E| vs u_val, sign retained -- the form required "
                 "by Validation Procedure rev 2 sec 3-5, not a yes/no. Item 6 closes.",
   "item7_note": "Memo cross-checks the geometry revision: run geometry is revC, matching the "
                  "mesh-build timestamp (10/09 AM) and the certified as-tested geometry; revD "
                  "(transmitted 10/09 16:12) is neither meshed nor certified. Item 7's cross-check is satisfied."
 },
 "stamp": "CFD thermal analysis only. Fire-resistance rating certified separately by others."
}

with open(OUT, "w") as f:
    json.dump(R, f, indent=2, ensure_ascii=False)

# ---------------------------------------------------------------------------
# Console summary (for the record).
# ---------------------------------------------------------------------------
print("=== CFDME-2025-041 E119 companion-simulation validation — computed results ===")
print(f"Geometry match (revC vs certified): {geom_match}")
print(f"Governing criterion: single-point rise {RISE_SP_C:.0f} degC ({325} degF) above {AMBIENT_C:.0f} degC ambient")
print(f"  Test (D):  reached at {D_min:.0f} min (TC-6 over tie course)")
print(f"  Run  (S):  reached at {S_min:.2f} min  -> nearest minute {round(S_min)} min")
print(f"  Average criterion: test {D_avg_min:.0f} min, run {S_avg_min:.2f} min -> {round(S_avg_min)} min")
print(f"  Separation: test {test_sep_min:.0f} min, run {run_sep_min:.2f} min -> {round(run_sep_min)} min")
print(f"  Gov point above mean at governance: test {gov_point_above_mean_test:.0f} degC, run {gov_point_above_mean_run:.2f} degC -> {round(gov_point_above_mean_run)} degC")
print(f"E = S - D = {S_min:.2f} - {D_min:.0f} = +{E_min:.2f} min (nearest {round(E_min)} min)")
print(f"Acceptance |E| <= 10% of D = {acceptance_min:.2f} min (nearest {round(acceptance_min)} min) -> {'MET' if criterion_met else 'NOT MET'}")
print(f"u_val = sqrt({u_num}^2+{u_inp}^2+{u_exp}^2) = {u_val_exact:.3f} min -> +/-{u_val_min} min ; |E| {'<=' if within_uncertainty else '>'} u_val -> {'within uncertainty' if within_uncertainty else 'RESOLVED AS MODEL ERROR'}")
print(f"Largest prediction clearing criterion: {largest_pred_clear_min:.2f} min (nearest {round(largest_pred_clear_min)} min); run exceeds by {miss_by_min:.2f} min")
print(f"Bianca revised {D_revised_min:.0f} min -> adopted as D? NO. If substantiated: {rating_if_substantiated}")
print(f"Current certified rating: 1-hour (118 min is {shortfall_current_min:.0f} min short of 2-hour/{TWO_HOUR_RUNG_MIN} min)")
print(f"Stub prediction (131 min) stands as sim output? YES ; validation claim stands? NO")
print(f"Rework started? {rework_started}")
print(f"results.json written to {OUT}")
