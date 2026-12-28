#!/usr/bin/env python3
"""
CFDME-2025-041 Transient Solve Disposition — Deterministic Calculation Model
============================================================================
Single source of truth for every engineering quantity cited in the disposition
technical note on the third steady-solve attempt for the Ocotillo desert-fire
case.  All values computed here; structured output written to results.json.

Units: SI throughout (per CFDME Units SOP rev 2).
"""
import json, math, os

# ===========================================================================
# 1.  PHYSICAL CONSTANTS AND FIRE-SOURCE PARAMETERS
#     Sources: scoping memo 20251008 (Sections 3-5); grid study; SOW 3.1
# ===========================================================================
G       = 9.81          # m/s^2   gravitational acceleration
D_CHAR  = 3.0           # m       LES sub-domain segment (characteristic fire diameter)
Q_DOT   = 30.1e6       # W       total heat release rate (30.1 MW)
RHO_INF = 1.204         # kg/m^3  ambient density (reference atmosphere)
CP      = 1005.0        # J/(kg K) specific heat
T_INF   = 293.15        # K       ambient temperature (reference atmosphere)

# ===========================================================================
# 2.  PUFFING FREQUENCY  (Cetegen-Ahmed; Modeling Standard Fire rev4 §4)
#     f = 1.5 * D^(-1/2)  Hz,  D in metres
# ===========================================================================
F_PUFF  = 1.5 * D_CHAR ** (-0.5)          # Hz   exact from formula
T_PUFF  = 1.0 / F_PUFF                     # s    puffing period

# ===========================================================================
# 3.  PLUME CHARACTERISTIC DIAMETER D*  (QA Verification Standard rev3 §2)
#     D* = ( Q / (rho * cp * T * sqrt(g)) )^(2/5)
# ===========================================================================
D_STAR  = (Q_DOT / (RHO_INF * CP * T_INF * math.sqrt(G))) ** (2.0/5.0)  # m  (computed)
D_STAR_DOC = 3.76   # m  — value of record per scoping memo §5 and three-grid study
# (memo intermediate (27.08)^(2/5) rounds to 3.76; deterministic recompute gives 3.74;
#  both yield D*/dx inside the [5,10] band, so the LES resolution verdict is unchanged)

# ===========================================================================
# 4.  FINE-GRID RESOLUTION
# ===========================================================================
DX_FINE = 0.5                             # m   background cell size
D_STAR_OVER_DX = D_STAR / DX_FINE         # dimensionless

# ===========================================================================
# 5.  RUN OBSERVATIONS — ATTEMPT 3 (steady solve, 09-Oct-2025)
#     Source: log.solve_20251009_attempt3.txt closing narrative
# ===========================================================================
T_RUN   = 1.15                             # s   observed probe oscillation period
F_RUN   = 1.0 / T_RUN                      # Hz  observed frequency
T_AMP_K = 40.0                            # K   peak-to-peak T oscillation (probe 0)
UZ_AMP  = 2.4                             # m/s peak-to-peak Uz oscillation (probe 0)
ITERATIONS_A3 = 800                        # outer SIMPLE iterations reached
WALL_CLOCK_A3_MIN = 6*60 + 41             # min  6 h 41 m
WALL_CLOCK_A3_H   = 6 + 41/60.0           # h
CORES_A3 = 64
USER_CPU_HOURS_A3 = 424.3

# Grid-study puffing period (separate transient LES, fine grid)
T_GRID_FINE = 1.15                         # s

# ===========================================================================
# 6.  CLOSENESS — run vs Cetegen-Ahmed prediction
# ===========================================================================
PERIOD_DIFF_PCT = abs(T_RUN - T_PUFF) / T_PUFF * 100.0      # %
FREQ_DIFF_PCT  = abs(F_RUN - F_PUFF) / F_PUFF * 100.0       # %

# ===========================================================================
# 7.  STARTUP TIME  (grid study: initial transient clears by ~8 s)
# ===========================================================================
T_STARTUP = 8.0                            # s

# ===========================================================================
# 8.  AUTHORIZED TIME-CONTROL BLOCK
#     Standard (Fire rev4 §4) mandates: application fireFoam, adjustTimeStep yes,
#     maxCo 0.9, writeControl adjustableRunTime.
#     Case-specific ceilings (standard leaves open):
#       maxDeltaT — reference dictionary governs: 0.01 s
#       writeInterval — largest allowed: T/25 (≥25 samples/period)
#       endTime — shortest allowed: startup + 20 puffing periods
# ===========================================================================
N_PUFF_MIN     = 20
END_TIME_MIN   = T_STARTUP + N_PUFF_MIN * T_PUFF        # s   shortest
N_SAMPLES_MIN  = 25
WRITE_INT_MAX  = T_PUFF / N_SAMPLES_MIN                 # s   largest

# Reference dictionary (fireFoam_transient_controlDict.txt) values carried
REF_startFrom       = "latestTime"
REF_startTime        = 0
REF_deltaT           = 0.001
REF_maxCo            = 0.9
REF_maxDeltaT        = 0.01          # s  — case-specific ceiling, ref governs
REF_writePrecision   = 8
REF_purgeWrite       = 0
REF_writeFormat      = "ascii"
REF_writeCompression = "off"
REF_timeFormat       = "general"
REF_runTimeModifiable= True

# ===========================================================================
# 9.  MULSHI DELIVERED controlDict  (Case/system/controlDict)
# ===========================================================================
MUL_endFrom         = "startTime"
MUL_endTime         = 2000
MUL_deltaT          = 0.01
MUL_adjustTimeStep  = "no"
MUL_writeControl    = "timeStep"
MUL_writeInterval   = 100
MUL_writePrecision  = 6
MUL_maxCo           = None        # absent
MUL_maxDeltaT       = None        # absent

# ===========================================================================
# 10. COST PROJECTION  (Falk runtime projection basis, 09-Oct-2025)
#     Fine-grid study run of record: 40 s simulated, 5 h 45 m wall clock
# ===========================================================================
T_SIM_STUDY      = 40.0                     # s
WC_STUDY_H       = 5.0 + 45.0/60.0          # h  (5 h 45 m)
WC_STUDY_MIN    = 5*60 + 45                # min

RATE_H_PER_S    = WC_STUDY_H / T_SIM_STUDY  # h/s   wall-clock per simulated second
RATE_MIN_PER_S  = WC_STUDY_MIN / T_SIM_STUDY  # min/s

# Per authorised case (using exact endTime)
WC_PER_CASE_MIN  = END_TIME_MIN * RATE_MIN_PER_S    # min
WC_PER_CASE_H    = END_TIME_MIN * RATE_H_PER_S      # h
WC_PER_CASE_HH   = int(WC_PER_CASE_MIN // 60)
WC_PER_CASE_MM   = round(WC_PER_CASE_MIN - WC_PER_CASE_HH*60)

# Full matrix (6 cases)
N_CASES          = 6
WC_MATRIX_MIN    = WC_PER_CASE_MIN * N_CASES
WC_MATRIX_HH     = int(WC_MATRIX_MIN // 60)
WC_MATRIX_MM     = round(WC_MATRIX_MIN - WC_MATRIX_HH*60)

# ===========================================================================
# 11. COURANT MARGIN  (fine-grid study)
# ===========================================================================
MAXCO_LIMIT      = 0.9
MAXCO_OBSERVED   = 0.90
COURANT_MARGIN   = MAXCO_LIMIT - MAXCO_OBSERVED
DT_AVG_STUDY     = 2.2e-3                     # s

N_TIME_STEPS_AUTH = END_TIME_MIN / DT_AVG_STUDY
N_WRITES_AUTH     = END_TIME_MIN / WRITE_INT_MAX
SAMPLES_PER_PERIOD_CHK = T_PUFF / WRITE_INT_MAX

# ===========================================================================
# 12. ATTEMPT 3 vs AUTHORISED CASE
# ===========================================================================
RATIO_A3_AUTH    = WALL_CLOCK_A3_H / WC_PER_CASE_H
DIFF_A3_AUTH_MIN = WALL_CLOCK_A3_MIN - WC_PER_CASE_MIN
DIFF_A3_AUTH_HH  = int(abs(DIFF_A3_AUTH_MIN) // 60)
DIFF_A3_AUTH_MM  = round(abs(DIFF_A3_AUTH_MIN) - DIFF_A3_AUTH_HH*60)

# ===========================================================================
# 13. INLET DEFINING SETTINGS  (carry forward; attempt-3 log)
# ===========================================================================
INLET_Uref = 8.0           # m/s
INLET_Zref = 6.1           # m  (20 ft reference height, per SOW 3.1)
INLET_z0   = 0.03          # m  (buffelgrass roughness)
INLET_d    = 0.0           # m  (displacement height)
INLET_dir_deg = 240        # degrees (compass / flowDir)
INLET_dir_rad = math.radians(INLET_dir_deg)
INLET_flowDir = (math.cos(INLET_dir_rad), math.sin(INLET_dir_rad), 0.0)

# ===========================================================================
# 14. PRODUCTION MESH  (snappyHexMesh log, 09-Oct-2025)
# ===========================================================================
MESH_CELLS_PROD = 11214862
MESH_DOMAIN_TOP = 40.0      # m  (production domain; study domain z = 60 m)
MESH_STUDY_FINE_CELLS = 11196000
MESH_STUDY_FINE_TOP   = 60.0
MESH_NONORTH_MAX = 58.34    # deg (limit 65)
MESH_SKEW_MAX    = 2.14     # (limit 4)
MESH_ASPECT_MAX  = 8.42     # (advisory)
MESH_CHECK       = "Mesh OK"

# Pope resolved-TKE (study fine grid)
POPE_K_RES_FRAC = 0.84      # k_res/(k_res+k_sgs)

# ===========================================================================
# ASSEMBLE RESULTS
# ===========================================================================
R = {
    "project": "CFDME-2025-041",
    "case": "Ocotillo WUI Wildfire, Phase 1",
    "disposition_date": "10/10/2025",

    "puffing_frequency_Hz": round(F_PUFF, 2),
    "puffing_frequency_exact_Hz": F_PUFF,
    "puffing_period_s": round(T_PUFF, 2),
    "puffing_period_exact_s": T_PUFF,
    "fire_diameter_D_m": D_CHAR,
    "cetegen_ahmed_formula": "f = 1.5 * D^(-1/2) Hz",

    "D_star_m": D_STAR_DOC,
    "D_star_exact_m": round(D_STAR, 4),
    "D_star_note": "value of record per scoping memo section 5 and three-grid study; deterministic recompute = 3.7423 m",
    "dx_fine_m": DX_FINE,
    "D_star_over_dx": round(D_STAR_DOC / DX_FINE, 2),
    "D_star_over_dx_computed": round(D_STAR / DX_FINE, 2),
    "Q_dot_MW": Q_DOT/1e6,
    "pope_resolved_tke_fraction": POPE_K_RES_FRAC,

    "run_observed_period_s": T_RUN,
    "run_observed_freq_Hz": round(F_RUN, 2),
    "run_T_amplitude_K": T_AMP_K,
    "run_Uz_amplitude_mps": UZ_AMP,
    "grid_study_fine_period_s": T_GRID_FINE,
    "period_closeness_pct": round(PERIOD_DIFF_PCT, 2),
    "freq_closeness_pct": round(FREQ_DIFF_PCT, 2),

    "startup_time_s": T_STARTUP,
    "n_puffing_periods_min": N_PUFF_MIN,
    "end_time_min_s": round(END_TIME_MIN, 2),
    "end_time_exact_s": END_TIME_MIN,
    "n_samples_per_period_min": N_SAMPLES_MIN,
    "write_interval_max_s": round(WRITE_INT_MAX, 4),
    "write_interval_exact_s": WRITE_INT_MAX,
    "samples_per_period_check": round(SAMPLES_PER_PERIOD_CHK, 1),

    "authorized_controlDict": {
        "application": "fireFoam",
        "startFrom": REF_startFrom,
        "startTime": REF_startTime,
        "stopAt": "endTime",
        "endTime_s": round(END_TIME_MIN, 2),
        "deltaT": REF_deltaT,
        "adjustTimeStep": "yes",
        "writeControl": "adjustableRunTime",
        "writeInterval_s": round(WRITE_INT_MAX, 4),
        "purgeWrite": REF_purgeWrite,
        "writeFormat": REF_writeFormat,
        "writePrecision": REF_writePrecision,
        "writeCompression": REF_writeCompression,
        "timeFormat": REF_timeFormat,
        "runTimeModifiable": REF_runTimeModifiable,
        "maxCo": REF_maxCo,
        "maxDeltaT_s": REF_maxDeltaT,
    },

    "mulshi_controlDict": {
        "application": "fireFoam",
        "startFrom": MUL_endFrom,
        "startTime": 0,
        "stopAt": "endTime",
        "endTime": MUL_endTime,
        "deltaT": MUL_deltaT,
        "adjustTimeStep": MUL_adjustTimeStep,
        "writeControl": MUL_writeControl,
        "writeInterval": MUL_writeInterval,
        "purgeWrite": 0,
        "writeFormat": "ascii",
        "writePrecision": MUL_writePrecision,
        "writeCompression": "off",
        "timeFormat": "general",
        "runTimeModifiable": True,
        "maxCo": MUL_maxCo,
        "maxDeltaT": MUL_maxDeltaT,
    },

    "differing_entries": [
        ("startFrom",       "startTime",        "latestTime"),
        ("endTime",         2000,               round(END_TIME_MIN, 2)),
        ("deltaT",          0.01,               0.001),
        ("adjustTimeStep",  "no",               "yes"),
        ("writeControl",    "timeStep",         "adjustableRunTime"),
        ("writeInterval",   100,               round(WRITE_INT_MAX, 4)),
        ("writePrecision",  6,                  8),
        ("maxCo",           "absent",           0.9),
        ("maxDeltaT",       "absent",           0.01),
    ],

    "cost": {
        "study_simulated_s": T_SIM_STUDY,
        "study_wall_clock_min": WC_STUDY_MIN,
        "study_wall_clock_h": round(WC_STUDY_H, 2),
        "rate_h_per_s": round(RATE_H_PER_S, 6),
        "rate_min_per_s": round(RATE_MIN_PER_S, 4),
        "per_case_wall_clock_min": round(WC_PER_CASE_MIN, 1),
        "per_case_wall_clock_h": round(WC_PER_CASE_H, 2),
        "per_case_hh": WC_PER_CASE_HH,
        "per_case_mm": WC_PER_CASE_MM,
        "n_cases": N_CASES,
        "matrix_wall_clock_min": round(WC_MATRIX_MIN, 1),
        "matrix_wall_clock_h": round(WC_MATRIX_MIN/60.0, 2),
        "matrix_hh": WC_MATRIX_HH,
        "matrix_mm": WC_MATRIX_MM,
    },

    "courant": {
        "maxCo_limit": MAXCO_LIMIT,
        "maxCo_observed": MAXCO_OBSERVED,
        "courant_margin": round(COURANT_MARGIN, 4),
        "dt_avg_study_s": DT_AVG_STUDY,
        "n_time_steps_authorized": round(N_TIME_STEPS_AUTH, 0),
        "n_writes_authorized": round(N_WRITES_AUTH, 0),
    },

    "attempt3": {
        "wall_clock_min": WALL_CLOCK_A3_MIN,
        "wall_clock_h": round(WALL_CLOCK_A3_H, 2),
        "cores": CORES_A3,
        "user_cpu_hours": USER_CPU_HOURS_A3,
        "iterations": ITERATIONS_A3,
        "ratio_to_authorized": round(RATIO_A3_AUTH, 2),
        "diff_min": round(abs(DIFF_A3_AUTH_MIN), 1),
        "diff_hh": DIFF_A3_AUTH_HH,
        "diff_mm": DIFF_A3_AUTH_MM,
    },

    "inlet": {
        "Uref_mps": INLET_Uref,
        "Zref_m": INLET_Zref,
        "z0_m": INLET_z0,
        "d_m": INLET_d,
        "flowDir_deg": INLET_dir_deg,
        "flowDir_vector": [round(INLET_flowDir[0],4), round(INLET_flowDir[1],4), round(INLET_flowDir[2],4)],
        "bc_type": "atmBoundaryLayerInletVelocity",
    },

    "mesh": {
        "production_cells": MESH_CELLS_PROD,
        "production_domain_top_m": MESH_DOMAIN_TOP,
        "study_fine_cells": MESH_STUDY_FINE_CELLS,
        "study_fine_domain_top_m": MESH_STUDY_FINE_TOP,
        "nonorth_max_deg": MESH_NONORTH_MAX,
        "skew_max": MESH_SKEW_MAX,
        "aspect_max": MESH_ASPECT_MAX,
        "checkMesh": MESH_CHECK,
        "nonorth_limit_deg": 65,
        "skew_limit": 4,
    },

    "standards": {
        "modeling_standard": "CFDME_Modeling_Standards_Fire_rev4",
        "verification_standard": "CFDME_QA_Verification_Standard_rev3",
        "units_sop": "CFDME_Units_SOP_rev2",
        "falk_basis": "20251009_Falk_runtime_projection_basis.eml",
    },

    "reviewer": {
        "name": "Marguerite Falk, PE",
        "title": "Technical Director & Reviewing Engineer",
        "pe_number": "AZ PE #42798",
    },
    "principal": {
        "name": "Gordon Selby, PE",
        "title": "Owner & Principal Engineer",
        "pe_number": "AZ PE #48213",
    },
    "stamp_boundary": "CFD thermal analysis only. Fire-resistance rating certified separately by others.",
}

out_path = "/filesystem/CFDME-2025-041/results.json"
os.makedirs(os.path.dirname(out_path), exist_ok=True)
with open(out_path, "w") as f:
    json.dump(R, f, indent=2)

# Console summary
print("=" * 70)
print("CFDME-2025-041  Transient Solve Disposition — Calculation Summary")
print("=" * 70)
print(f"Puffing frequency  f = {F_PUFF:.4f} Hz  (reported {F_PUFF:.2f} Hz)")
print(f"Puffing period     T = {T_PUFF:.4f} s   (reported {T_PUFF:.2f} s)")
print(f"D*                 = {D_STAR:.4f} m")
print(f"D*/dx              = {D_STAR_OVER_DX:.4f}  (band 5-10)")
print(f"Run period         = {T_RUN:.2f} s   (freq {F_RUN:.4f} Hz)")
print(f"Period closeness   = {PERIOD_DIFF_PCT:.2f} %")
print(f"Freq closeness     = {FREQ_DIFF_PCT:.2f} %")
print(f"Startup            = {T_STARTUP:.2f} s")
print(f"endTime (shortest) = {END_TIME_MIN:.4f} s  (reported {END_TIME_MIN:.2f} s)")
print(f"writeInt (largest) = {WRITE_INT_MAX:.6f} s  (reported {WRITE_INT_MAX:.4f} s)")
print(f"Samples/period     = {T_PUFF/WRITE_INT_MAX:.1f}")
print(f"--- Cost ---")
print(f"Study: {T_SIM_STUDY:.1f} s sim, {WC_STUDY_MIN} min wall ({WC_STUDY_H:.2f} h)")
print(f"Rate: {RATE_H_PER_S:.6f} h/s = {RATE_MIN_PER_S:.4f} min/s")
print(f"Per case: {WC_PER_CASE_MIN:.1f} min = {WC_PER_CASE_HH}h {WC_PER_CASE_MM}m")
print(f"Matrix ({N_CASES}): {WC_MATRIX_MIN:.1f} min = {WC_MATRIX_HH}h {WC_MATRIX_MM}m")
print(f"--- Courant ---")
print(f"maxCo limit={MAXCO_LIMIT}, observed={MAXCO_OBSERVED}, margin={COURANT_MARGIN:.4f}")
print(f"dt_avg={DT_AVG_STUDY} s, n_steps={N_TIME_STEPS_AUTH:.0f}, n_writes={N_WRITES_AUTH:.0f}")
print(f"--- Attempt 3 ---")
print(f"Wall clock: {WALL_CLOCK_A3_MIN} min = {WALL_CLOCK_A3_H:.2f} h, {CORES_A3} cores")
print(f"vs authorized: {RATIO_A3_AUTH:.2f}x, diff {abs(DIFF_A3_AUTH_MIN):.1f} min")
print(f"--- Inlet ---")
print(f"Uref={INLET_Uref} m/s, Zref={INLET_Zref} m, z0={INLET_z0} m, dir={INLET_dir_deg} deg")
print(f"flowDir=({INLET_flowDir[0]:.4f}, {INLET_flowDir[1]:.4f}, {INLET_flowDir[2]:.4f})")
print(f"--- Mesh ---")
print(f"Production: {MESH_CELLS_PROD:,} cells, top z={MESH_DOMAIN_TOP} m")
print(f"Study fine: {MESH_STUDY_FINE_CELLS:,} cells, top z={MESH_STUDY_FINE_TOP} m")
print(f"checkMesh: {MESH_CHECK}, non-orth {MESH_NONORTH_MAX} (lim 65), skew {MESH_SKEW_MAX} (lim 4)")
print(f"\nResults written to {out_path}")
