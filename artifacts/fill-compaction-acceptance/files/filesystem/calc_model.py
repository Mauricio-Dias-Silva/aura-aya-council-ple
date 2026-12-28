#!/usr/bin/env python3
"""
calc_model.py - Single source of truth for Birchwood Village Package A,
Item 054 materials acceptance determination: slab-on-grade fill compaction,
Block A, Lift 6, Field Density Report SF-26-0708 (tests FD-14..FD-17).

All engineering quantities are computed here and written to results.json with
explicit units. Deliverables are generated from these values only.

Acceptance basis: Specification Section 31 20 00 (Rev.3, 03/06/2026), Article 3.4.B,
evaluated against the governing laboratory compaction reference for the placed
material, ASTM D1557 Method C (Vantree report VMT-25-0918-P04, 09/18/2025).
"""
import json

# ------------------------------------------------------------------
# 1. GOVERNING LABORATORY REFERENCE (acceptance denominators)
#    Source: Vantree report VMT-25-0918-P04, ASTM D1557 Method C
#    Material: Larchwood Pit structural fill, USCS SM/SW-SM
# ------------------------------------------------------------------
D1557_GD_MAX = 128.4   # pcf - maximum dry density (modified Proctor, Method C)
D1557_WOPT  = 9.2      # %   - optimum moisture content (modified Proctor, Method C)
D1557_REPORT = "VMT-25-0918-P04"
D1557_DATE   = "09/18/2025"
D1557_SOURCE = "Larchwood Pit - Package A structural fill (stockpile north of Block C, approved per RFI 079)"
D1557_USCS   = "SM / SW-SM"
D1557_P200   = 9.4     # % passing No. 200 sieve (<= 12 required)
D1557_PI     = 0       # non-plastic (<= 6 required) - NP

# ------------------------------------------------------------------
# 2. SUPERSEDED / WRONG REFERENCE actually used by the field report
#    Source: Vantree report VMT-2024-0403-P1B, ASTM D698 Method A
#    Material: Wexford Ridge Borrow - Phase 1 source (off-site borrow), CL-ML silty clay
# ------------------------------------------------------------------
D698_GD_MAX = 118.6    # pcf
D698_WOPT   = 12.1     # %
D698_REPORT = "VMT-2024-0403-P1B"
D698_DATE   = "04/03/2024"
D698_SOURCE = "Wexford Ridge Borrow - Phase 1 source (off-site borrow)"
D698_USCS   = "CL-ML"
D698_P200   = 68.0     # % passing No. 200
D698_PI     = 11.0     # plasticity index (LL=32, PL=21)

# ------------------------------------------------------------------
# 3. ACCEPTANCE LIMITS per Spec 31 20 00 Art. 3.4.B
#    Density:  >= 95% of D1557 gamma_d,max   (AND measured per ASTM D6938)
#    Moisture: within -1% to +2% of D1557 w_opt   (at EACH test location)
#    BOTH criteria independently at each test location (Art. 3.4.D)
# ------------------------------------------------------------------
DENSITY_PCT_MIN = 95.0                      # % of D1557 max dry density
DENSITY_LIMIT_PCF = 0.95 * D1557_GD_MAX    # pcf minimum in-place dry density
MOISTURE_DEV_LO = -1.0                      # % below optimum
MOISTURE_DEV_HI =  2.0                      # % above optimum
MOISTURE_MIN = D1557_WOPT + MOISTURE_DEV_LO  # 8.2 %
MOISTURE_MAX = D1557_WOPT + MOISTURE_DEV_HI  # 11.2 %
# (limits for the wrong D698 reference, for the adversarial cross-check)
D698_MOIST_MIN = D698_WOPT + MOISTURE_DEV_LO  # 11.1
D698_MOISTURE_MAX = D698_WOPT + MOISTURE_DEV_HI  # 14.1

# ------------------------------------------------------------------
# 4. FIELD TEST DATA - Field Density Report SF-26-0708 (07/08/2026 tested, 07/09/2026 issued)
#    All four tests: Lift 6, El. 748.6 ft, Block A slab-on-grade subgrade
#    Method: ASTM D6938 nuclear gauge, direct transmission, 6-in probe depth
# ------------------------------------------------------------------
LIFT = 6
LIFT_ELEV = 748.6
LIFT_AREA_SF = 11400.0          # plan area of Block A slab-on-grade pad (sf)
LOOSE_LIFT_IN = 8.0             # loose lift thickness (in) - <= 12 allowed
COMPACTED_LIFT_IN = 7.2         # compacted lift thickness (in)
FREQ_PER_SF = 5000.0            # one test per 5,000 sf per lift (Art 3.4.B/3.7.A)
FREQ_MIN_PER_LIFT = 3           # not fewer than 3 tests per lift (Art 3.7.A.1)

tests = [
    {"id": "FD-14", "grid": "B-3", "rho_d": 124.8, "w": 6.1, "elev": 748.6},
    {"id": "FD-15", "grid": "D-5", "rho_d": 123.5, "w": 9.8, "elev": 748.6},
    {"id": "FD-16", "grid": "F-4", "rho_d": 122.9, "w": 10.4, "elev": 748.6},
    {"id": "FD-17", "grid": "G-2", "rho_d": 126.1, "w": 5.8, "elev": 748.6},
]

# ------------------------------------------------------------------
# 5. COMPUTE: per-test evaluation against BOTH reference bases
# ------------------------------------------------------------------
import math
def evaluate(tests, gd_max, wopt, m_min, m_max, label):
    out = []
    for t in tests:
        pct_comp = t["rho_d"] / gd_max * 100.0
        w_dev = t["w"] - wopt
        density_pass = t["rho_d"] >= 0.95 * gd_max        # >= 95% of max dry density
        moisture_pass = (t["w"] >= m_min) and (t["w"] <= m_max)
        overall = density_pass and moisture_pass
        out.append({
            "id": t["id"], "grid": t["grid"], "rho_d_pcf": t["rho_d"], "w_pct": t["w"],
            "pct_compaction": round(pct_comp, 3),
            "moisture_deviation_pct": round(w_dev, 3),
            "density_pass": bool(density_pass),
            "moisture_pass": bool(moisture_pass),
            "overall_pass": bool(overall),
            "disposition": "ACCEPT" if overall else "REJECT",
        })
    return {"basis": label, "gd_max_pcf": gd_max, "wopt_pct": wopt,
            "density_limit_pcf": round(0.95*gd_max,4), "moisture_min_pct": m_min,
            "moisture_max_pct": m_max, "results": out,
            "n_pass": sum(1 for r in out if r["overall_pass"]),
            "n_fail": sum(1 for r in out if not r["overall_pass"])}

eval_d1557 = evaluate(tests, D1557_GD_MAX, D1557_WOPT, MOISTURE_MIN, MOISTURE_MAX,
                       "ASTM D1557 Method C (governing) - VMT-25-0918-P04")
eval_d698  = evaluate(tests, D698_GD_MAX,  D698_WOPT,  D698_MOIST_MIN, D698_MOISTURE_MAX,
                       "ASTM D698 Method A (wrong reference used by report) - VMT-2024-0403-P1B")

# Verify the report's tabulated % compaction matches its D698 denominators (sanity)
report_pct_check = []
for t in tests:
    calc = t["rho_d"] / D698_GD_MAX * 100.0
    report_pct_check.append({"id": t["id"], "computed_against_D698_pct": round(calc,3)})

# ------------------------------------------------------------------
# 6. TESTING FREQUENCY CHECK (Art 3.4.B / 3.7.A)
# ------------------------------------------------------------------
tests_required = max(math.ceil(LIFT_AREA_SF / FREQ_PER_SF), FREQ_MIN_PER_LIFT)
tests_taken = len(tests)
freq_met = tests_taken >= tests_required

# ------------------------------------------------------------------
# 7. BUILD results.json
# ------------------------------------------------------------------
results = {
    "record": {
        "project": "Birchwood Village Expansion Program - Package A",
        "owner": "Thornbury State University - Office of Capital Programs",
        "owners_representative": "Thelbridge Project Management Services",
        "contractor": "Rowan Bay Constructors, Inc.",
        "testing_laboratory": "Vantree Materials Testing, LLC (Owner's independent lab)",
        "specification": "Section 31 20 00 - Earth Moving, Rev.3, issued 03/06/2026 (Calloway Braddock Structural Engineers, LLC)",
        "verification_register_item": "054",
        "register_due_date": "2026-07-20",
        "area_of_work": "Block A slab-on-grade structural fill, Lift 6, El. 748.6 ft",
        "field_density_report": "SF-26-0708",
        "date_tested": "2026-07-08",
        "date_issued": "2026-07-09",
        "test_ids": ["FD-14","FD-15","FD-16","FD-17"],
    },
    "acceptance_basis": {
        "specification_article": "31 20 00 Article 3.4.B (clarified Rev.3)",
        "lab_reference_standard": "ASTM D1557 Method C (modified Proctor, 56,000 ft-lbf/ft3)",
        "field_test_standard": "ASTM D6938 (nuclear gauge, direct transmission)",
        "governing_proctor_report": D1557_REPORT,
        "governing_proctor_date": D1557_DATE,
        "governing_proctor_source": D1557_SOURCE,
        "governing_proctor_uscs": D1557_USCS,
        "governing_proctor_pct_passing_no200": D1557_P200,
        "density_minimum_pct_of_max": DENSITY_PCT_MIN,
        "density_minimum_dry_density_pcf": round(DENSITY_LIMIT_PCF, 4),
        "density_minimum_dry_density_pcf_reported": 122.0,
        "moisture_window_low_pct": MOISTURE_MIN,
        "moisture_window_high_pct": MOISTURE_MAX,
        "moisture_window_text": "-1% to +2% of optimum (9.2%) => 8.2% to 11.2%",
        "both_criteria_required_per_location": True,
        "basis_established_by": [
            "Spec 31 20 00 Art 1.2 (D698 historical only; D1557 governing for Package A structural fill)",
            "Spec 31 20 00 Art 1.4.C (denominators = D1557 on material actually placed)",
            "Spec 31 20 00 Art 2.1.D (lab values are the denominators for Art 3.4.B)",
            "Spec 31 20 00 Art 3.4.B/3.4.D (acceptance limits and both-criteria rule)",
            "Proctor report VMT-25-0918-P04 statement: supersedes earlier Proctor; acceptance vs 128.4 pcf / 9.2%",
            "Contractor placement log RB-FPR-BA-2026, Note 5 and Cover: governing Proctor = VMT-25-0918-P04, D1557, 128.4/9.2",
        ],
    },
    "wrong_reference_used_by_report": {
        "report_proctor_standard": "ASTM D698 Method A (standard Proctor, 12,375 ft-lbf/ft3)",
        "report_proctor_report": D698_REPORT,
        "report_proctor_date": D698_DATE,
        "report_proctor_source": D698_SOURCE,
        "report_proctor_uscs": D698_USCS,
        "report_proctor_pct_passing_no200": D698_P200,
        "report_proctor_pi": D698_PI,
        "report_proctor_gd_max_pcf": D698_GD_MAX,
        "report_proctor_wopt_pct": D698_WOPT,
        "why_wrong": [
            "D698 is not the acceptance basis for Package A structural fill (Spec Art 1.2.1)",
            "D698 material (Wexford Ridge CL-ML silty clay, 68% passing #200, PI=11) is not the placed material and does not meet structural fill gradation (<=12% #200, PI<=6)",
            "VMT-2024-0403-P1B is a Phase 1 borrow characterization report, explicitly superseded by VMT-25-0918-P04",
            "Denominators must be D1557 Method C on the material actually placed (Art 1.4.C, 2.1.D, 3.7.C)",
        ],
    },
    "evaluation_governing_D1557": eval_d1557,
    "evaluation_wrong_D698_crosscheck": eval_d698,
    "report_percent_compaction_sanity": report_pct_check,
    "testing_frequency": {
        "lift": LIFT,
        "lift_area_sf": LIFT_AREA_SF,
        "criterion_per_sf": FREQ_PER_SF,
        "minimum_per_lift_floor": FREQ_MIN_PER_LIFT,
        "tests_required": tests_required,
        "tests_taken": tests_taken,
        "frequency_met": bool(freq_met),
        "note": "1 test per 5,000 sf per lift and not fewer than 3 per lift (Art 3.4.B/3.7.A.1)",
    },
    "field_testing_procedure": {
        "method": "ASTM D6938 nuclear gauge, direct transmission",
        "probe_depth_in": 6.0,
        "gauge": "Troxler Model 3440, S/N 34-047162",
        "gauge_annual_calibration": "2026-02-06 (factory, on file)",
        "standard_count_checked_test_day": True,
        "report_issued_within_24h": True,
        "lift_loose_thickness_in": LOOSE_LIFT_IN,
        "lift_max_loose_allowed_in": 12.0,
        "lift_thickness_compliant": LOOSE_LIFT_IN <= 12.0,
        "raw_data_recorded": True,
    },
    "reporting_deficiencies": [
        "Wrong laboratory reference: D698 Method A (118.6/12.1) used instead of governing D1557 Method C (128.4/9.2)",
        "Density-only disposition: report states 'accepted for density' - Art 3.4.D forbids acceptance on density alone",
        "No moisture-criterion evaluation, no moisture deviation from optimum reported - Art 3.7.B requires it",
        "No per-test accept/reject disposition against Art 3.4.B - Art 3.7.B requires it",
        "Denominators do not correspond to material actually placed - Art 3.7.C non-conforming",
    ],
    "placement_record_support": {
        "subgrade_proof_rolled": "2026-06-18, loaded tandem-axle dump truck, Vantree present",
        "subgrade_written_acceptance": "Thelbridge memo TPM-26-063, 2026-06-18",
        "production_test_strip": "2026-06-19, witnessed by Vantree and Thelbridge; 6 passes CS56B + pneumatic follow-pass, 8-in loose",
        "borrow_source": "Stockpile north of Block C (Larchwood Pit), approved for reuse per RFI 079 (closed 2025-10-10)",
        "lift_by_lift_testing": "Lifts 1-5 reports FDR-BA-01..05 (3 tests each); Lift 6 = SF-26-0708",
        "log_correctly_identifies_governing_proctor": True,
        "log_governing_proctor_stated": "VMT-25-0918-P04, ASTM D1557 Method C, 128.4 pcf / 9.2%",
    },
    "determination": {
        "result": "REJECTED",
        "summary": "Lift 6 NOT accepted as placed and reported. Against the governing ASTM D1557 Method C denominators (128.4 pcf / 9.2%), all four tests pass density but FD-14 (w=6.1%, dev -3.1%) and FD-17 (w=5.8%, dev -3.4%) FAIL the moisture criterion (below 8.2%). FD-15 and FD-16 pass both criteria. Two of four test locations non-conforming; lift cannot be accepted (Art 3.4.C/3.4.D).",
        "passing_locations": ["FD-15 (Grid D-5)", "FD-16 (Grid F-4)"],
        "failing_locations": ["FD-14 (Grid B-3) - moisture too dry", "FD-17 (Grid G-2) - moisture too dry"],
        "report_conclusion_invalid": True,
    },
    "actions_before_build_on_fill": [
        "Rework FD-14 (Grid B-3) and FD-17 (Grid G-2) areas: scarify, moisture-condition to 8.2-11.2%, recompact (Art 3.4.C)",
        "Retest reworked areas by Vantree against D1557 Method C denominators; both density and moisture must pass at each retest location (Art 3.4.C.2)",
        "Re-issue/correct Field Density Report SF-26-0708 (or supplementary report) evaluated against ASTM D1557 Method C, reporting density AND moisture, moisture deviation, and per-test accept/reject per Art 3.7.B/3.4.D",
        "Audit Lifts 1-5 reports FDR-BA-01..05 to confirm correct D1557 denominators were used; rework/retest any deficient lift",
        "Thelbridge written acceptance of the completed structural fill before capillary break course or slab-on-grade construction",
        "Do not release the 07/22/2026 permanent-work hold-point for work bearing on this fill until resolved (Marlbeck directive 07/06/2026; Kendrow pour-readiness 07/14/2026)",
        "Protect accepted fill from disturbance/softening/freezing until covered (Art 3.8)",
    ],
}

with open("/filesystem/results.json", "w") as f:
    json.dump(results, f, indent=2)

# Console summary
print("RESULTS WRITTEN to /filesystem/results.json")
print()
print("ACCEPTANCE BASIS: ASTM D1557 Method C, gd_max=%.1f pcf, wopt=%.1f%%" % (D1557_GD_MAX, D1557_WOPT))
print("  Density limit  : >= %.2f pcf (95%% of %.1f)" % (DENSITY_LIMIT_PCF, D1557_GD_MAX))
print("  Moisture window: %.1f%% to %.1f%%  (wopt-1 to wopt+2)" % (MOISTURE_MIN, MOISTURE_MAX))
print()
print("EVALUATION vs GOVERNING D1557 (128.4 / 9.2):")
for r in eval_d1557["results"]:
    print("  %s Grid %s : rho_d=%.1f pcf  w=%.1f%%  %%comp=%.1f  dev=%+.1f  D=%s M=%s -> %s"
          % (r["id"], r["grid"], r["rho_d_pcf"], r["w_pct"], r["pct_compaction"],
             r["moisture_deviation_pct"], r["density_pass"], r["moisture_pass"], r["disposition"]))
print("  PASS=%d  FAIL=%d" % (eval_d1557["n_pass"], eval_d1557["n_fail"]))
print()
print("ADVERSARIAL CHECK vs WRONG D698 (118.6 / 12.1) the report used:")
for r in eval_d698["results"]:
    print("  %s : %%comp=%.1f  dev=%+.1f  D=%s M=%s -> %s"
          % (r["id"], r["pct_compaction"], r["moisture_deviation_pct"],
             r["density_pass"], r["moisture_pass"], r["disposition"]))
print("  PASS=%d  FAIL=%d  (all fail moisture even against the wrong basis)" % (eval_d698["n_pass"], eval_d698["n_fail"]))
print()
print("Report's tabulated %%comp check (should match its D698 denominators):")
for c in report_pct_check:
    print("  %s : %.2f%%" % (c["id"], c["computed_against_D698_pct"]))
print()
print("FREQUENCY: lift area %.0f sf -> required %d tests; taken %d -> %s"
      % (LIFT_AREA_SF, tests_required, tests_taken, "MET" if freq_met else "NOT MET"))
print()
print("DETERMINATION: %s" % results["determination"]["result"])
print(results["determination"]["summary"])
