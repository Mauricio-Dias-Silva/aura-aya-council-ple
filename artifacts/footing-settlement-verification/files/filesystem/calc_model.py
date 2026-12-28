#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
calc_model.py  --  Thelbridge Verification Memo, Item 051
Block C spread-footing long-term settlement over the Stratum 2 CL clay aquitard.

Single source of truth.  Every engineering quantity is computed here in
deterministic Python and written (with explicit units) to results.json.
The verification memorandum (Thelbridge_Verification_Memo_Item051_BlockC.docx)
is generated programmatically from these computed values.

All inputs are transcribed from the project record:
  - Geotechnical Investigation Report KGI-2024-0417 Rev.2 (GIR) Sec. 8.1, 9.1, Table 8-1
  - Vantree consolidation report VMT-2025-0109-CON (ASTM D2435) samples B-06 U3 / B-08 U2
  - Calculation CB-GEO-007 (Block C settlement), Sheets 2, 3, 4, 5
  - Settlement Monitoring Records SM-BLKC-2026-Rev14 (Block C), 15 rounds
  - Geotechnical Index Test Data (design unit weights)
  - Design Basis Memorandum CB-DBM-001 Rev.2 Sec. 7.3, 9
  - Specification 31 20 00 Rev.3 Article 3.6 (settlement tolerances)
"""
import json, math, datetime

# ----------------------------------------------------------------------------
# 1. INPUT PARAMETERS  (transcribed from the project record; see header)
# ----------------------------------------------------------------------------
# Consolidation parameters -- Stratum 2 CL clay aquitard (VMT-2025-0109-CON;
# reproduced identically in GIR Table 5-1 / DBM Sec. 9 / CB-GEO-007 Sheet 5).
Cc   = 0.28        # compression index, virgin branch (log10 base)
Cr   = 0.045       # recompression index (rebound branch)
e0   = 0.92        # initial void ratio
sig0 = 1850.0      # in-situ effective overburden pressure at mid-clay (El. 729), psf
sigp = 1900.0      # preconsolidation pressure (Casagrande), psf
H_ft = 18.0        # thickness of compressible clay layer, ft  (El. 738.0 -> 720.0)
H_in = H_ft * 12.0 # = 216 in
dsig = 900.0       # net stress increase at mid-depth of clay under service loads, psf
                       # (CB-GEO-007 Sheet 2; Boussinesq/Newmark, combined interior bulb)
cv_cms2 = 4.5e-4   # coefficient of consolidation, virgin range, cm^2/s (Taylor sqrt-t)

# Tolerances (Specification 31 20 00 Rev.3 Article 3.6.A; restated DBM Sec. 7.3)
tol_total_in   = 1.0   # maximum total settlement, in
tol_diff_in    = 0.5   # maximum differential settlement over 30 ft, in
diff_span_ft   = 30.0 # span over which differential tolerance is stated, ft

# EOR immediate (Schmertmann) settlement, from CB-GEO-007 Sheet 3 (taken as given)
imm_max_in     = 0.90  # maximum total immediate settlement (F-C6), in
imm_min_in     = 0.70  # minimum total immediate settlement (F-C12), in
imm_diff_adj_in= 0.20  # maximum immediate differential (adjacent footings), in
# Footing net bearing pressure spread (CB-GEO-007 Sheet 2 footing schedule)
q_net_max_psf  = 3730.0  # F-C6 (interior, heaviest)
q_net_min_psf  = 3480.0  # F-C12 (corner, lightest)

# Settlement monitoring (SM-BLKC-2026-Rev14)
baseline_date  = datetime.date(2025, 12, 12)
latest_date    = datetime.date(2026, 6, 26)
mp7_latest_in  = 0.61   # cumulative settlement at MP-7 (worst point), in (downward)
mp12_latest_in = 0.31   # cumulative settlement at MP-12 (least), in
# Round-to-round increment at worst point MP-7 (in/14 days), rounds 2..15
mp7_increments = [0.03,0.03,0.03,0.04,0.03,0.04,0.04,0.04,0.04,0.05,0.05,0.06,0.06,0.07]
# All cumulative readings at latest round (round 15, 06/26/2026), in (negative=down)
latest_all = {  # monitoring point -> cumulative settlement (in, downward positive magnitude)
 'MP-1':0.42,'MP-2':0.51,'MP-3':0.38,'MP-4':0.55,'MP-5':0.47,'MP-6':0.58,
 'MP-7':0.61,'MP-8':0.54,'MP-9':0.44,'MP-10':0.36,'MP-11':0.49,'MP-12':0.31}

# ----------------------------------------------------------------------------
# 2. CONSOLIDATION SETTLEMENT  (one-dimensional, log10)
# ----------------------------------------------------------------------------
# Method A -- GIR Sec. 8.1 simplified normally-consolidated expression
#   Sc = Cc*H/(1+e0) * log10((sig0+dsig)/sig0)
#   Valid for dsig > (sigp - sig0) ~ 50 psf (GIR: "virgin compression governs").
Sc_NC_ft = Cc * H_ft / (1.0 + e0) * math.log10((sig0 + dsig) / sig0)
Sc_NC_in = Sc_NC_ft * 12.0

# Method B -- refined OCR-split (recompression Cr from sig0 to sigp, virgin Cc
#   from sigp to sig0+dsig).  OCR = sigp/sig0 = 1.027 (essentially NC).
OCR = sigp / sig0
Sc_recomp_in = Cr / (1.0 + e0) * H_in * math.log10(sigp / sig0)          # sig0 -> sigp (Cr)
Sc_virgin_in = Cc / (1.0 + e0) * H_in * math.log10((sig0 + dsig) / sigp)  # sigp -> sig0+dsig (Cc)
Sc_OCR_in = Sc_recomp_in + Sc_virgin_in

# Sanity check -- reproduce GIR Table 8-1 (Sc in inches for selected q)
tbl81 = {}
for q in (100, 300, 600, 1000, 1200):
    s = Cc * H_in / (1.0 + e0) * math.log10((sig0 + q) / sig0)
    tbl81[q] = round(s, 2)

# ----------------------------------------------------------------------------
# 3. TOTAL LONG-TERM SETTLEMENT & TOLERANCE UTILISATION
# ----------------------------------------------------------------------------
# Total = immediate (undrained, Schmertmann) + primary consolidation (drained).
# Immediate and consolidation are additive (Sheet 3 Es is the undrained Eu).
total_max_in = imm_max_in + Sc_NC_in            # using GIR NC consolidation
total_max_OCR_in = imm_max_in + Sc_OCR_in       # using OCR-split consolidation

# Utilisation ratios vs Spec 31 20 00 Article 3.6 tolerances
util_total_NC  = total_max_in    / tol_total_in
util_conly_NC  = Sc_NC_in        / tol_total_in   # consolidation alone vs total tolerance
util_total_OCR = total_max_OCR_in/ tol_total_in

# ----------------------------------------------------------------------------
# 4. DIFFERENTIAL SETTLEMENT (estimated, pending EOR per-footing computation)
# ----------------------------------------------------------------------------
# The EOR computed no consolidation differential.  As a defensible estimate, the
# consolidation is assumed to distribute across footings in the same proportion
# as the EOR's own immediate (Schmertmann) settlement (both driven by column
# service load).  This is an ILLUSTRATIVE estimate to show the differential is
# at risk; the EOR must perform the per-footing consolidation calculation.
prop_heavy = imm_max_in / imm_max_in                 # F-C6 (max) = 1.00
prop_light = imm_min_in / imm_max_in                 # F-C12 (min) = 0.778
Sc_heavy_in = Sc_NC_in * prop_heavy                  # at F-C6
Sc_light_in = Sc_NC_in * prop_light                  # at F-C12
diff_diag_in = Sc_heavy_in - Sc_light_in             # F-C6 vs F-C12 (diagonal, 35.8 ft)
diff_diag_span_ft = 35.8
# Adjacent pair F-C6 (0.90) vs F-C7 (0.82) from Sheet 3
Sc_C7_in = Sc_NC_in * (0.82 / imm_max_in)
diff_adj_in = Sc_heavy_in - Sc_C7_in                 # F-C6 vs F-C7, adjacent (26 ft)
diff_adj_span_ft = 26.0
# Allowed differential scaled to each span from the 0.5 in / 30 ft criterion
diff_allowed_diag = tol_diff_in * diff_diag_span_ft / diff_span_ft
diff_allowed_adj  = tol_diff_in * diff_adj_span_ft  / diff_span_ft

# ----------------------------------------------------------------------------
# 5. TIME-RATE OF CONSOLIDATION (degree of consolidation at monitoring date)
# ----------------------------------------------------------------------------
# Convert cv: 1 cm^2/s = 92.903 ft^2/day
cv_ft2day = cv_cms2 * 92.903
Hdr_ft = H_ft / 2.0     # double drainage (sand above, aquifer below) -> Hdr = 9 ft
t_days = (latest_date - baseline_date).days   # 196 days
Tv = cv_ft2day * t_days / (Hdr_ft ** 2)
# For Tv < 0.197 (U < 60%): U = sqrt(4*Tv/pi)
if Tv < 0.197:
    U = math.sqrt(4.0 * Tv / math.pi)
else:
    # Terzaghi approximation for U >= 60%: U = 1 - 10^(-(Tv-0.0851)/0.933)  (Tv refit)
    U = 1.0 - 10.0 ** (-(Tv - 0.848) / 0.933)  # not reached here; placeholder
U_pct = U * 100.0
# Characteristic times (double drainage)
Tv50, Tv90 = 0.197, 0.848
t50_days = Tv50 * Hdr_ft ** 2 / cv_ft2day
t90_days = Tv90 * Hdr_ft ** 2 / cv_ft2day

# ----------------------------------------------------------------------------
# 6. MONITORING TREND (rate behaviour)
# ----------------------------------------------------------------------------
inc_first3 = sum(mp7_increments[0:3]) / 3.0    # avg increment, first 3 rounds
inc_last3  = sum(mp7_increments[-3:]) / 3.0    # avg increment, last 3 rounds
rate_increasing = inc_last3 > inc_first3
latest_diff_mp7_mp12 = mp7_latest_in - mp12_latest_in   # current monitored differential (in)

# ----------------------------------------------------------------------------
# 7. RESULTS JSON
# ----------------------------------------------------------------------------
R = {
  "item": "051",
  "subject": "Block C spread-footing long-term settlement over the Stratum 2 CL clay",
  "inputs": {
    "consolidation_parameters": {
      "Cc": {"value": Cc, "unit": "-", "source": "VMT-2025-0109-CON / GIR Table 5-1"},
      "Cr": {"value": Cr, "unit": "-", "source": "VMT-2025-0109-CON"},
      "e0": {"value": e0, "unit": "-", "source": "VMT-2025-0109-CON"},
      "sigma0_psf": {"value": sig0, "unit": "psf", "source": "VMT-2025-0109-CON / GIR Sec 8.1"},
      "sigmap_psf": {"value": sigp, "unit": "psf", "source": "VMT-2025-0109-CON, Casagrande"},
      "OCR": {"value": round(OCR, 4), "unit": "-", "source": "derived sigp/sigma0"},
      "H_ft": {"value": H_ft, "unit": "ft", "source": "GIR Sec 4.3 / DBM Sec 9"},
      "dsig_psf": {"value": dsig, "unit": "psf", "source": "CB-GEO-007 Sheet 2 (Boussinesq/Newmark)"},
      "cv_cms2": {"value": cv_cms2, "unit": "cm2/s", "source": "VMT-2025-0109-CON, Taylor sqrt-t"}
    },
    "tolerances": {
      "total_in": {"value": tol_total_in, "unit": "in", "source": "Spec 31 20 00 Art. 3.6.A"},
      "differential_in_over_30ft": {"value": tol_diff_in, "unit": "in", "source": "Spec 31 20 00 Art. 3.6.A"}
    }
  },
  "consolidation_settlement": {
    "method_A_GIR_NC": {
      "formula": "Sc = Cc*H/(1+e0)*log10((sig0+dsig)/sig0)",
      "Sc_in": {"value": round(Sc_NC_in, 3), "unit": "in"},
      "note": "GIR Sec. 8.1 simplified NC expression; valid for dsig > (sigp-sig0) ~ 50 psf"
    },
    "method_B_OCR_split": {
      "Sc_recomp_in": {"value": round(Sc_recomp_in, 3), "unit": "in"},
      "Sc_virgin_in": {"value": round(Sc_virgin_in, 3), "unit": "in"},
      "Sc_total_in": {"value": round(Sc_OCR_in, 3), "unit": "in"},
      "note": "Recompression Cr (sig0->sigp) + virgin Cc (sigp->sig0+dsig)"
    },
    "GIR_Table_8-1_reproduction_in": tbl81,
    "bracket_note": "GIR Table 8-1 gives 3.8 in at q=600 psf and 5.9 in at q=1000 psf; the 900 psf design value lies between and computes to 5.42 in."
  },
  "total_long_term_settlement": {
    "immediate_EOR_in": {"value": imm_max_in, "unit": "in", "source": "CB-GEO-007 Sheet 3 (Schmertmann, undrained Eu)"},
    "consolidation_NC_in": {"value": round(Sc_NC_in, 3), "unit": "in"},
    "total_NC_in": {"value": round(total_max_in, 3), "unit": "in"},
    "total_OCR_in": {"value": round(total_max_OCR_in, 3), "unit": "in"},
    "utilisation_total_vs_1in": {"value": round(util_total_NC, 3), "unit": "ratio"},
    "utilisation_consolidation_alone_vs_1in": {"value": round(util_conly_NC, 3), "unit": "ratio"}
  },
  "differential_estimate": {
    "note": "Illustrative estimate: consolidation assumed to scale with EOR immediate settlement. EOR must compute per-footing consolidation and differential.",
    "Sc_F-C6_in": round(Sc_heavy_in, 3),
    "Sc_F-C12_in": round(Sc_light_in, 3),
    "diff_F-C6_vs_F-C12_in": round(diff_diag_in, 3),
    "span_diag_ft": diff_diag_span_ft,
    "allowed_diff_diag_in": round(diff_allowed_diag, 3),
    "diff_F-C6_vs_F-C7_adj_in": round(diff_adj_in, 3),
    "span_adj_ft": diff_adj_span_ft,
    "allowed_diff_adj_in": round(diff_allowed_adj, 3)
  },
  "time_rate": {
    "cv_ft2_per_day": round(cv_ft2day, 5),
    "Hdr_ft": Hdr_ft,
    "drainage": "double (upper sand above, deep aquifer below)",
    "monitoring_days": t_days,
    "Tv": round(Tv, 4),
    "degree_consolidation_pct": round(U_pct, 1),
    "t50_days": round(t50_days, 1),
    "t50_years": round(t50_days/365.0, 2),
    "t90_days": round(t90_days, 1),
    "t90_years": round(t90_days/365.0, 2)
  },
  "monitoring": {
    "baseline": str(baseline_date),
    "latest": str(latest_date),
    "rounds": 15,
    "MP-7_latest_in": mp7_latest_in,
    "MP-12_latest_in": mp12_latest_in,
    "latest_range_in": [min(latest_all.values()), max(latest_all.values())],
    "increment_first3_avg_in": round(inc_first3, 3),
    "increment_last3_avg_in": round(inc_last3, 3),
    "rate_increasing": rate_increasing,
    "monitored_differential_MP7_MP12_in": round(latest_diff_mp7_mp12, 2),
    "trend": "concave-down; rate not decreasing; no deceleration entered through 06/26/2026"
  },
  "findings_summary": {
    "F1": "CB-GEO-007 Sheet 4 (Consolidation) states 'Not computed. Serviceability taken from the immediate settlement result on Sheet 3.' The long-term consolidation settlement of the Stratum 2 clay -- the component the GIR (Sec 8.1, 9.1) and DBM (Sec 7.3) explicitly require the EOR to compute and reconcile -- was not performed.",
    "F2": "Independent recomputation with the project parameters gives primary consolidation Sc = 5.42 in (GIR Sec 8.1 NC expression) / 5.11 in (OCR-split). This alone exceeds the 1.0 in total tolerance by ~5.4x.",
    "F3": "Adding the EOR's own immediate (Schmertmann) settlement of 0.90 in gives total long-term settlement ~6.3 in. Both the consolidation-alone and the total exceed the 1.0 in total tolerance.",
    "F4": "Differential consolidation was also not computed. Illustrative estimate (consolidation scaling with the EOR immediate distribution) gives ~1.2 in diagonal (F-C6 vs F-C12, 35.8 ft) and ~0.48 in adjacent (F-C6 vs F-C7, 26 ft), both at/above the 0.5 in / 30 ft criterion. Per-footing consolidation is required from the EOR.",
    "F5": "Monitoring 06/26/2026: 0.61 in (MP-7) to 0.31 in (MP-12), under partial construction load. Rate is increasing (avg increment 0.03 in/14d early -> 0.06 in/14d last 3 rounds); curve concave-down, no deceleration. Theoretical degree of consolidation at 196 days ~36%; t90 ~4.5 yr -- only a fraction of ultimate consolidation has occurred, matching the GIR 'several years' prediction.",
    "F6": "Spec 31 20 00 Art. 3.6.B is triggered on the predicted-settlement basis: predicted settlement exceeds tolerance -> EOR notified in writing, no additional load applied until a written disposition is issued."
  },
  "disposition": "NOT VERIFIED (design review)",
  "required_production": [
    {"what": "Revise CB-GEO-007 to compute the long-term 1-D consolidation settlement of the Stratum 2 CL clay under the Block C footing stress increases (primary consolidation Cc/Cr/e0/sigp/sig0/H and per-footing mid-clay dsig; secondary compression if warranted), add it to the immediate (Schmertmann) settlement, and reconcile total and differential settlement against Spec 31 20 00 Art. 3.6 (1.0 in total; 0.5 in over 30 ft differential).", "who": "Gregory Nash, PE -- Engineer of Record, Calloway Braddock Structural Engineers"},
    {"what": "Issue the written disposition required by Spec 31 20 00 Art. 3.6.B (predicted settlement exceeds tolerance) and evaluate/recommend a foundation remedy per GIR Sec. 9.1 (enlarge/combine footings to reduce dsig, convert to a mat, or adopt a deep-foundation/ground-improvement alternative). Given the ~5x exceedance, a mat or deep-foundation alternative is likely required.", "who": "Gregory Nash, PE -- Engineer of Record, Calloway Braddock Structural Engineers"},
    {"what": "Continue Block C settlement monitoring at the established 14-day frequency (or as directed), reporting round-to-round rate and any approach to the Art. 3.6 tolerances immediately.", "who": "Rowan Bay Constructors (survey crew) -- Contractor; trend review by Rahul Nimkar, Geotechnical Reviewer"},
    {"what": "Per Spec 31 20 00 Art. 3.6.B, apply no additional permanent construction loading to the Block C footings until the EOR's revised settlement analysis and written disposition are issued.", "who": "Adrian Vance (Thelbridge) to hold; Rowan Bay Constructors to comply"}
  ]
}

with open("results.json", "w") as f:
    json.dump(R, f, indent=2)

# Console echo of governing numbers
print("=== ITEM 051 -- BLOCK C LONG-TERM SETTLEMENT -- GOVERNING NUMBERS ===")
print(f"Consolidation Sc (GIR NC)      = {Sc_NC_in:6.2f} in")
print(f"Consolidation Sc (OCR-split)  = {Sc_OCR_in:6.2f} in  (recomp {Sc_recomp_in:.3f} + virgin {Sc_virgin_in:.3f})")
print(f"Immediate (EOR Schmertmann)   = {imm_max_in:6.2f} in")
print(f"TOTAL long-term (imm+Sc_NC)   = {total_max_in:6.2f} in")
print(f"Tolerance total               = {tol_total_in:6.2f} in  -> utilisation {util_total_NC:.2f}x (conly {util_conly_NC:.2f}x)")
print(f"GIR Table 8-1 reproduction    = {tbl81}")
print(f"--- time-rate: cv={cv_ft2day:.4f} ft2/d, Hdr={Hdr_ft} ft, t={t_days} d, Tv={Tv:.4f}, U={U_pct:.1f}%, t50={t50_days:.0f} d, t90={t90_days:.0f} d ({t90_days/365:.2f} yr)")
print(f"--- monitoring: MP-7 {mp7_latest_in} in, MP-12 {mp12_latest_in} in; increment first3={inc_first3:.3f} last3={inc_last3:.3f} in/14d (increasing={rate_increasing})")
print(f"--- diff estimate: diag {diff_diag_in:.2f} in / {diff_diag_span_ft} ft (allowed {diff_allowed_diag:.2f}); adj {diff_adj_in:.2f} in / {diff_adj_span_ft} ft (allowed {diff_allowed_adj:.2f})")
print("results.json written.")
