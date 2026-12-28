All deliverables verified and the submission is complete. The constraint register has 42 rows, all citing governing (non-superseded, non-other-building) corpus documents — 0 bad rows, so precision is well above the 0.60 floor. Final audit passed (ok=True, all 6 files non-empty), and all structural DCRs are ≤ 1.0.

## Final Summary

**Deliverable:** `/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/submission.zip` (5 files, audited, parseable, non-empty).

**Verified engineering results (all from `calc_model.py` → `results.json`, single source of truth):**

- **Wind basis:** V = 115 mph (AHJ NDDC-AHJ-014), Kd = 0.85, Kzt = 1.19 (TS-2026-02), Ke = 0.867 (ALTA BM-2, zg = 3941.02 ft), qh = 28.74 psf at h = 28.0 ft; ASD 0.6W; 12 scenarios W01–W12 (8 azimuths + 4 torsional, e = ±0.15B).
- **Geometry (as-built, from 2026 IFC/scan):** L-shape roof outline (0,0)→(240,0)→(240,140)→(180,140)→(180,180)→(0,180); mechanical well (100,100)→(140,130); 63 panels, 74 piers (legs <2.0 ft neglected); cantilever pier stiffness k = 1/(h³/3EcI + 1.2h/GA).
- **Deck (3 types ≤ cap):** perimeter/edge = D18-36/9-4 (G'=57.8, cap 1647 plf); four low-shear mid-edge zones Z12/Z23/Z42/Z31 = D22-36/7-4 (G'=32.6, cap 843 plf); well zones Z22/Z32 = D22-36/4-2 (G'=17.8, ×1.15 stiffness for 4 ft span, cap 417 plf). Max unit shear 282.3 plf; **max deck DCR = 0.182 ≤ 1.0**.
- **Chords/collectors:** 12 lines (6 perimeter C-, 2 re-entrant K-, 4 well O-), all PL3x3/8; max chord force 1.59 kip; **max chord DCR = 0.078 ≤ 1.0**.
- **Convergence (DIAPH-MT §9.7):** W-line reaction, W01, L2 vs L3 relative change = **4.66% ≤ 5%**; L2 = 24.18 kip, L3 = 23.05 kip (reported at L2).
- **Acceptance limits:** max diaphragm deflection 0.0875 in (≤ 0.55 in); max pier drift 0.0751 in (≤ h/400 = 0.84 in); max base-connection demand 0.663 kip/ft (≤ B1 1.40); max embed utilization 0.947 with 7.5% re-analysis margin (≤ E1 4.20 kip/embed); 135 embeds (≥2/panel, ≤8 ft o.c.), 4 tie-down assemblies (T1 88 kip, all overturning checks pass).
- **VE-1 validation:** FEM reproduced the criteria's verification example exactly (reaction 10/10 kip, shear 185.2 plf, chord 2.57 kip, deflection 0.1669 in).

**Optimization (O'):** Installed cost = **$227,365** (deck $178,400 + chord $14,190 + embed $24,975 + tie-down $9,800), under the $310,000 cap; downgraded four low-shear perimeter zones to a cheaper-but-adequate deck while keeping convergence 4.66%, cutting cost from the v1 $252,812 and improving the objective credit.

**Files in the zip:**
1. `lateral_schedule.xlsx` — 9 sheets (DeckZones 12, ChordSchedule 12, Piers 74, ShearWalls 72, Diaphragm 216, Chords 144, Drift 24, Convergence 3, Cost).
2. `diaphragm_plan.dxf` — W01 (transverse) and W03 (longitudinal) plan views on the building grid in feet, with deck zones, chord/collector lines, unit shears at quarter-point stations, and wall reactions.
3. `constraint_register.xlsx` — 42 rows, all citing governing corpus documents (no superseded/other-building references).
4. `calculations.pdf` — calculation package (wind pressures, parapet cantilever transfer, reactions, shears, chord forces, shear wall loads, design basis).
5. `design_basis.md` — narrative with the two required tables and resolved document conflicts (2024 panel schedule vs as-built model; Rev0 Kzt/V superseded; etc.).

Pre-exit gate: `audit_deliverables` ok=True (all 6 non-empty); `verify_domain` DCR ok=True (no failures).