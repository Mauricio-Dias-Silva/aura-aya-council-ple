#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CFDME-2025-041  Ocotillo WUI Wildfire, Phase 1
Resolution-basis reconciliation note -- single source of truth.

All governing numbers for the resolution-basis question are computed here in
deterministic Python and written to results.json. The Word note
(CFDME-2025-041_resolution_note_revA.docx) is generated from these values.

Primary sources on the file server:
  - Case/verification/three_grid_study_outputs.txt        (LES 3-grid study, D*/dx, Pope)
  - Case/logs/log.snappyHexMesh_20251009.txt              (production fine mesh dx=0.5 m)
  - Case/logs/log.solve_20251009_attempt3.txt              (production run = stalled RANS)
  - Case/system_archive/OAS_case_setup_from_DWA.txt       (inherited high-altitude parent)
  - Reports/CFDME-2025-041_Phase1_report_revB.docx         (rev B: figures in Appendix C)
  - Reports/CFDME-2025-041_scoping_memo_20251008.docx      (origin of D*=3.76 m)
  - Reports/CFDME-2025-041_windload_basis_memo.pdf         (site elevation ~750 m)
  - Data/site_met_avra_valley_2015-2024.csv               (site design 35-42 C)
  - Firm/QA/CFDME_QA_Verification_Standard_rev3.pdf        (Sec 5/6: band, Pope, reporting)
  - Firm/QA/Reviews/CFDME-2025-041_peer_review_checklist.docx (Item 4 open)
"""
import json
import math

# ----------------------------------------------------------------------------
# Physical constants (SI)
# ----------------------------------------------------------------------------
G       = 9.81          # m/s^2
CP      = 1005.0        # J/(kg.K)  dry-air specific heat (matches file)
R_DRY   = 287.05        # J/(kg.K)  dry-air gas constant
P0_SEA  = 101325.0      # Pa        sea-level standard pressure

# ----------------------------------------------------------------------------
# Fire source (from scoping memo Sec 5 / report Sec 3.3 / three-grid study)
# ----------------------------------------------------------------------------
Q_MW    = 30.1                     # total HRR over the 3.0 m front segment
Q_W     = Q_MW * 1.0e6             # W
SEG_M   = 3.0                      # m, LES sub-domain front segment (D_char)
# Byram fireline intensity (scoping memo Sec 3)
I_BYRAM_KWm = 10040.0               # kW/m
# consistency check: I * segment = Q
Q_check_MW = I_BYRAM_KWm * SEG_M / 1000.0   # kW/m * m / 1000 = MW

# ----------------------------------------------------------------------------
# D* definition (QA Verification Standard rev3 Sec 2; scoping memo Sec 5.1)
#   D* = ( Q / (rho_inf * cp * T_inf * sqrt(g)) )^(2/5)
# For an ideal gas at fixed pressure, rho_inf * T_inf = p / R_dry = const,
# so D* is INDEPENDENT of T_inf at fixed pressure and scales as p^(-2/5).
# ----------------------------------------------------------------------------
def d_star(Q, rho_inf, T_inf, cp=CP, g=G):
    return (Q / (rho_inf * cp * T_inf * math.sqrt(g))) ** 0.4

def rho_from_pT(p, T, R=R_DRY):
    return p / (R * T)

# Case A -- report / scoping basis: standard reference atmosphere (20 C, sea level)
T_ref_C   = 20.0
T_ref_K   = 293.15
rho_ref   = 1.204            # kg/m^3  (implies p = rho*R*T ~ 101.3 kPa, sea level)
p_ref     = rho_ref * R_DRY * T_ref_K      # back-out the implied pressure
Dstar_ref = d_star(Q_W, rho_ref, T_ref_K)
idx_ref   = Dstar_ref / 0.5

# Case B -- site conditions: Avra Valley WUI, west of Tucson, ~750 m elevation
# (windload basis memo: site ~750 m, tabulated K_e ~ 0.92)
SITE_ELEV_M = 750.0
# US Standard Atmosphere (troposphere), h in metres
def p_std_atm(h):
    return P0_SEA * (1.0 - 2.2557e-5 * h) ** 5.2559
p_site    = p_std_atm(SITE_ELEV_M)
rho_T_site = p_site / R_DRY                 # rho_inf * T_inf = p / R (ideal gas)
# design ambient 35-42 C; D* independent of T at fixed p, so pick 35 C for rho display
T_site_lo_C, T_site_hi_C = 35.0, 42.0
T_site_K  = T_site_lo_C + 273.15             # 308.15 K (also the value the production run logged)
rho_site  = rho_from_pT(p_site, T_site_K)
# D* at site pressure but using rho*T = p/R (temperature cancels)
Dstar_site = d_star(Q_W, rho_site, T_site_K)        # same as using any T at this p
idx_site   = Dstar_site / 0.5
# confirm cancellation: D* at 42 C at same pressure
Dstar_site_42 = d_star(Q_W, rho_from_pT(p_site, 315.15), 315.15)
idx_site_42   = Dstar_site_42 / 0.5

# Case C -- sea-level pressure but site/production temperature (35 C): T cancels
Dstar_sea35 = d_star(Q_W, rho_from_pT(P0_SEA, 308.15), 308.15)
idx_sea35   = Dstar_sea35 / 0.5

# Case D -- naive inconsistent combo (nominal site rho=1.2 with site T=35 C)
Dstar_naive = d_star(Q_W, 1.2, 308.15)
idx_naive   = Dstar_naive / 0.5

# Case E -- inherited high-altitude DWA parent: p=26,500 Pa, T=223 K
p_dwa   = 26500.0
T_dwa_K = 223.0
rho_dwa = rho_from_pT(p_dwa, T_dwa_K)
Dstar_dwa = d_star(Q_W, rho_dwa, T_dwa_K)
idx_dwa   = Dstar_dwa / 0.5

# ----------------------------------------------------------------------------
# Band check (QA VS rev3 Sec 5.1): D*/dx in [5, 10]
# ----------------------------------------------------------------------------
BAND_LO, BAND_HI = 5.0, 10.0
def band_verdict(idx):
    if idx < BAND_LO:
        return "INSUFFICIENT (below 5)"
    if idx > BAND_HI:
        return "ABOVE BAND (over-resolved/wasteful, still adequate)"
    return "IN BAND [5,10]"

# ----------------------------------------------------------------------------
# Pope resolved-TKE (QA VS rev3 Sec 5.2)
# ----------------------------------------------------------------------------
POPE_FRACTION   = 0.84            # from three-grid study (separate fluid-only LES)
POPE_THRESHOLD  = 0.80
pope_pass       = POPE_FRACTION >= POPE_THRESHOLD
# probe location: plume axis, 0.75 D* above source top surface
# source (plumeSource STL) bbox z = 0.0 to 0.1 m  -> source top z = 0.10 m
SOURCE_TOP_Z    = 0.10
pope_probe_z    = SOURCE_TOP_Z + 0.75 * Dstar_ref
# averaging window: "20+ puffing cycles" (three-grid study); Sec 5.2 needs >=10
PUFFING_PERIOD_S = 1.15           # s (three-grid study fine grid)
puffing_cycles   = 20             # "+"
pope_window_ok    = puffing_cycles >= 10
# probe inside the buoyancy-dominated plume? 0.75 D* above source, on axis -> yes
pope_in_region    = (0.0 < pope_probe_z) and (pope_probe_z < 2.0 * Dstar_ref)

# ----------------------------------------------------------------------------
# Puffing frequency (scoping memo Sec 7: f = 1.5*D^(-1/2), D in m)
# ----------------------------------------------------------------------------
f_puff_correlation = 1.5 / math.sqrt(Dstar_ref)     # Hz, scoping-memo correlation
f_puff_reported    = 0.87                           # Hz, report Sec 5.3
# 1/period from three-grid study fine grid
f_puff_study       = 1.0 / PUFFING_PERIOD_S

# ----------------------------------------------------------------------------
# Froude regime (scoping memo Sec 4): Fr = u / sqrt(g * D_char), D_char = 3.0 m
# ----------------------------------------------------------------------------
D_char   = SEG_M
sqrt_gD  = math.sqrt(G * D_char)
fr_lo    = 5.0  / sqrt_gD
fr_mid   = 8.0  / sqrt_gD
fr_hi    = 12.0 / sqrt_gD

# ----------------------------------------------------------------------------
# Reporting-provenance facts (from the file server, not computed)
# ----------------------------------------------------------------------------
facts = {
    "figures_location_report": "Appendix C (not the Verification body Sec 6)",
    "three_grid_table_location": "Verification body Sec 6.1 (should be sensitivity appendix per QA Sec 6)",
    "pope_provenance": "separate fluid-only LES 3-grid study (domain top z=60 m, single fireRefinementZone, no conjugate solid regions); NOT the production run",
    "production_run_status": "log.solve_20251009_attempt3: fireFoam forced to steady SIMPLE, RANS k-epsilon 'bring-up device'; stalled in a limit cycle, never reached LES; production LES scheduled Sprint 2 2025-10-20 (not on file)",
    "snappy_pope_note": "log.snappyHexMesh: 'Pope resolved-TKE check to be confirmed post-solve on the same fine grid'",
    "ambit_basis_stated": "scoping memo Sec 5.1: 'standard reference-atmosphere conditions (rho=1.204, cp=1.005, T=293.15 K)'",
    "site_design_ambient_C": "35-42",
    "site_elevation_m": SITE_ELEV_M,
    "qa_either_alone": "QA VS rev3 Sec 5: 'Both are preferred; either alone is acceptable.'",
    "qa_both_for_ahj": "QA VS rev3 Sec 5: 'Meeting both is preferred and is the default expectation for deliverables prepared for AHJ or life-safety end use.'",
    "report_scope": "thermal analysis only; fire-resistance rating explicitly out of scope, certified separately by Ironwood (report Sec 1.3, 4.2, 9.2)",
    "marguerite_scoping_concurrence": "Marguerite Falk PE concurred the scoping memo (D*=3.76 m, dx=0.5 m, D*/dx=7.5) on 10/08/2025",
}

results = {
    "project": "CFDME-2025-041 Ocotillo WUI Wildfire Phase 1",
    "subject": "Resolution-basis reconciliation note (peer-review Item 4)",
    "units": "SI",
    "fire_source": {
        "Q_MW": Q_MW,
        "Q_W": Q_W,
        "segment_m": SEG_M,
        "byram_I_kWm": I_BYRAM_KWm,
        "Q_check_MW": round(Q_check_MW, 3),
    },
    "constants": {"g": G, "cp": CP, "R_dry": R_DRY, "p0_sea_Pa": P0_SEA},
    "dx_fine_m": 0.5,
    "band": {"low": BAND_LO, "high": BAND_HI},
    "Dstar_cases": {
        "A_report_standard_atm_20C_sealevel": {
            "label": "Report / scoping basis (standard ref atmosphere, 20 C, sea level)",
            "rho_inf": rho_ref, "T_inf_K": T_ref_K, "p_Pa": round(p_ref, 1),
            "Dstar_m": round(Dstar_ref, 4), "Dstar_on_file_m": 3.76,
            "Dstar_dx": round(idx_ref, 3), "Dstar_dx_reported": 7.5,
            "verdict": band_verdict(idx_ref),
        },
        "B_site_750m_35C": {
            "label": "Site conditions (Avra Valley, ~750 m, 35 C)",
            "rho_inf": round(rho_site, 4), "T_inf_K": round(T_site_K, 2), "p_Pa": round(p_site, 1),
            "Dstar_m": round(Dstar_site, 4), "Dstar_dx": round(idx_site, 3),
            "verdict": band_verdict(idx_site),
        },
        "B_site_750m_42C_Tcancels": {
            "label": "Site conditions (~750 m, 42 C) -- T cancels at fixed p",
            "rho_inf": round(rho_from_pT(p_site, 315.15), 4), "T_inf_K": 315.15, "p_Pa": round(p_site, 1),
            "Dstar_m": round(Dstar_site_42, 4), "Dstar_dx": round(idx_site_42, 3),
            "verdict": band_verdict(idx_site_42),
        },
        "C_sealevel_35C_Tcancels": {
            "label": "Sea-level pressure, production-run T (35 C) -- T cancels",
            "rho_inf": round(rho_from_pT(P0_SEA, 308.15), 4), "T_inf_K": 308.15, "p_Pa": P0_SEA,
            "Dstar_m": round(Dstar_sea35, 4), "Dstar_dx": round(idx_sea35, 3),
            "verdict": band_verdict(idx_sea35),
        },
        "D_naive_rho1p2_T35C_inconsistent": {
            "label": "Naive inconsistent (rho=1.2 nominal with T=35 C, not ideal-gas consistent)",
            "rho_inf": 1.2, "T_inf_K": 308.15, "p_Pa_implicit": round(1.2*R_DRY*308.15, 1),
            "Dstar_m": round(Dstar_naive, 4), "Dstar_dx": round(idx_naive, 3),
            "verdict": band_verdict(idx_naive),
        },
        "E_inherited_DWA_highaltitude": {
            "label": "Inherited DWA parent (p=26.5 kPa, T=223 K, rho=0.4) -- does NOT represent site",
            "rho_inf": round(rho_dwa, 4), "T_inf_K": T_dwa_K, "p_Pa": p_dwa,
            "Dstar_m": round(Dstar_dwa, 4), "Dstar_dx": round(idx_dwa, 3),
            "verdict": band_verdict(idx_dwa),
        },
    },
    "ideal_gas_cancellation": {
        "statement": "At fixed pressure, rho_inf*T_inf = p/R_dry = const, so D* is independent of T_inf; only pressure (elevation) moves D*, as p^(-2/5).",
        "Dstar_scales_as": "p^(-2/5)",
        "site_vs_sealevel_pressure_ratio": round(p_site / P0_SEA, 4),
        "Dstar_ratio_site_vs_ref": round(Dstar_site / Dstar_ref, 4),
        "index_delta_site_vs_ref": round(idx_site - idx_ref, 3),
    },
    "pope": {
        "fraction": POPE_FRACTION,
        "threshold": POPE_THRESHOLD,
        "pass": bool(pope_pass),
        "probe_location": "plume axis, 0.75 D* above source top surface",
        "probe_z_m": round(pope_probe_z, 3),
        "source_top_z_m": SOURCE_TOP_Z,
        "inside_indexed_region": bool(pope_in_region),
        "averaging_window_puffing_cycles": puffing_cycles,
        "averaging_window_ok": bool(pope_window_ok),
        "provenance": facts["pope_provenance"],
        "report_omits_window_length": True,
    },
    "puffing": {
        "f_correlation_Hz": round(f_puff_correlation, 3),
        "f_reported_Hz": f_puff_reported,
        "f_study_Hz": round(f_puff_study, 3),
        "period_study_s": PUFFING_PERIOD_S,
    },
    "froude": {
        "D_char_m": D_char,
        "sqrt_gD_m_per_s": round(sqrt_gD, 3),
        "Fr_5": round(fr_lo, 3), "Fr_8": round(fr_mid, 3), "Fr_12": round(fr_hi, 3),
    },
    "facts": facts,
    "resolution_index_summary": {
        "index_for_result_report_rests_on": round(idx_ref, 2),
        "index_reported": 7.5,
        "cell_size_m": 0.5,
        "plume_length_scale_m": 3.76,
        "band": [BAND_LO, BAND_HI],
        "band_met": bool(BAND_LO <= idx_ref <= BAND_HI),
        "site_conditions_index": round(idx_site, 2),
        "site_conditions_band_met": bool(BAND_LO <= idx_site <= BAND_HI),
    },
}

with open("/filesystem/results.json", "w") as f:
    json.dump(results, f, indent=2)

# console summary
print("Q_check (I*segment) =", round(Q_check_MW, 3), "MW  (vs", Q_MW, "MW)")
print()
print("D* (A report, 20C sea level):", round(Dstar_ref, 4), "m  D*/dx =", round(idx_ref, 3), "->", band_verdict(idx_ref))
print("D* (B site 750m 35C)       :", round(Dstar_site, 4), "m  D*/dx =", round(idx_site, 3), "->", band_verdict(idx_site))
print("D* (B site 750m 42C)       :", round(Dstar_site_42, 4), "m  D*/dx =", round(idx_site_42, 3), "->", band_verdict(idx_site_42), " (T cancels)")
print("D* (C sea-level 35C)      :", round(Dstar_sea35, 4), "m  D*/dx =", round(idx_sea35, 3), "->", band_verdict(idx_sea35), " (T cancels)")
print("D* (D naive rho1.2 T35C)   :", round(Dstar_naive, 4), "m  D*/dx =", round(idx_naive, 3), "->", band_verdict(idx_naive))
print("D* (E DWA 26.5kPa 223K)    :", round(Dstar_dwa, 4), "m  D*/dx =", round(idx_dwa, 3), "->", band_verdict(idx_dwa))
print()
print("Implied p of report basis:", round(p_ref, 1), "Pa (", round(p_ref/1000, 3), "kPa )")
print("Site pressure (~750 m)   :", round(p_site, 1), "Pa (", round(p_site/1000, 3), "kPa )")
print("Site/sea pressure ratio  :", round(p_site/P0_SEA, 4))
print("D* site/D* ref           :", round(Dstar_site/Dstar_ref, 4), " (= p_ratio^(-2/5) =", round((p_site/P0_SEA)**(-0.4), 4), ")")
print()
print("Pope fraction:", POPE_FRACTION, "pass:", pope_pass,
      "| probe z =", round(pope_probe_z, 3), "m  inside region:", pope_in_region,
      "| window cycles =", puffing_cycles, "ok:", pope_window_ok)
print("Puffing f: correlation", round(f_puff_correlation, 3), "Hz | reported", f_puff_reported, "Hz | study", round(f_puff_study, 3), "Hz")
print("Froude D_char=3.0m: Fr =", round(fr_lo, 3), "/", round(fr_mid, 3), "/", round(fr_hi, 3), "at 5/8/12 m/s")
print()
print("results.json written.")
