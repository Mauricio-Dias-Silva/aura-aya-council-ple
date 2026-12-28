## Final Summary

I delivered `output/submission.zip` at `/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip`, containing `conveyance_study.xlsx` (all 11 template sheets with live formulas) and `conveyance_study_report.md`. All quantities, rates and costs are computed deterministically in `calc_model.py` -> `output/results.json`; `build_workbook.py` builds the deliverables from those values. The package passed `audit_deliverables` (exit 0).

### Workbook sheets (row counts verified)
- **Items** (7): one row per circuit with recommended type, cable/conductor, sets, design current, ampacity per set, route length, total cost, $/LF.
- **Segments** (22): recommended route polylines with method, cover, duct rows/cols/size, spares, soil type, protective system, slope, dewatering, reinforcement.
- **Structures** (14): manholes, riser/tangent poles, pull boxes with coordinates and protective systems.
- **Pulls** (13): every cable pull with length, max tension, sidewall pressure, jam ratio, fill %.
- **Alternatives** (34): every item × every admissible conveyance type. Columns `direct_cost_usd` through `cost_per_lf_usd` are **live formulas** referencing labor/equipment/material/subcontract input cells and the Markups sheet (ACF, JOOH, HOOH, profit, bond, escalation, contingency, SIOH); `loaded_rate_usd` in LaborRates is a formula. Independent recalculation of every item's formula vs. stored total matches exactly (diff = 0).
- **Takeoff** (1172): the priced lines behind every alternative (labor-unit codes + supplier codes + SUB-HDD/SUB-JB/SUB-JS).
- **LaborRates** (9), **EquipmentRates** (10), **Markups** (9), **Register** (27), **Findings** (5).

### Recommendations and key results
| Item | Route | Recommended | Cable/Conductor | Sets | Design A | Amp/set | Length ft | Total $ | $/LF |
|------|-------|-------------|-----------------|------|----------|---------|-----------|---------|------|
| C01 | SS-1 F1 → MB-1 MSG-A | CEDB | 250 kcmil | 3 | 640 | 247 | 896 | 289,829 | 323.5 |
| C02 | SS-1 F2 → MB-1 MSG-B | CEDB | 250 kcmil | 3 | 560 | 247 | 1,152 | 353,667 | 307.0 |
| C03 | SS-1 F3 → CUP-1 | CEDB | 500 kcmil | 1 | 400 | 535 | 476 | 117,653 | 247.2 |
| C04 | CUP-1 E → LS-2 | CEDB | 250 kcmil | 1 | 60 | 247 | 1,220 | 229,901 | 188.5 |
| C05 | MB-1 MSG-A → USS-A1 | TRAY-LD | 500 kcmil | 1 | 200 | 535 | 400 | 92,940 | 232.4 |
| C06 | SS-1 F4 → GH-1 | OH | ACSR 1/0 | 1 | 40 | 181 | 1,972 | 127,673 | 64.8 |
| C07 | CUP-1 N → W-3 | CEDB | 250 kcmil | 1 | 120 | 247 | 584 | 146,364 | 250.8 |

### Engineering basis
- **Admissibility** follows IEDS Rev 3: 4.2 (primary = CEDB only; UEDB/DBC inadmissible); 4.3/4.7 (HDD only at road/rail/water crossings, not as sole conveyance — so the whole-run HDD alternative is marked inadmissible); 4.1 (OH permitted only outside industrial/dock-crane area, so only C06); 5.1 + UFC 3-520-01 (C05: RMC/TRAY-EN/TRAY-LD admissible, EMT inadmissible for MV).
- **Ampacity** per IEDS 4.6: manufacturer tables, rho of nearest boring, 25 °C earth ambient, circuits = occupied ducts; size also checked for short-circuit withstand at source fault current (0.5 s clearing).
- **Markups**: ACF 1.16, JOOH 9.5%, HOOH 4.5%, profit 7.9494% (weighted guidelines), effective bond 1.2472%, escalation 1.01939, contingency 5%, SIOH 5.7%; WD CA20260022 Mod 5.

### Findings reported (Government-furnished document errors)
F-1: C-101 W-12 record depth 72" vs SUE-measured 56" → used 56". F-2: B-7/B-10 soil Type C not B → used Type C (least stable layer). F-3: One-line E-001 shows F1 560 A vs settings schedule Rev D 640 A → used 640 A. F-4: Wage determination Mod 2 vs current Mod 5 → used Mod 5. F-5: Geotech 25 °C ambient vs ampacity tables at 20 °C → applied 25 °C correction.

This is my best final deliverable; it will be graded offline against the held-out verifier.