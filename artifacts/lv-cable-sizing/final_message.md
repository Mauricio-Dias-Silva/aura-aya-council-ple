## Final Summary

**Deliverable:** `/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip` — 5 top-level files, ~34 KB, passed `audit_deliverables` (exit=0, all 6 files non-empty).

### Files Delivered

| File | Contents |
|------|----------|
| `wire_schedule.csv` | 32 circuit rows × 27 columns (exact headers per brief); every connected-load circuit |
| `E-621_wire_schedule.dxf` | DXF with title block (project 4210, sheet E-621), 32 TEXT-entity schedule rows, abbreviation list |
| `calc_book.xlsx` | 3 sheets: `front_sheet` (18 params + total_usd), `duct_assignment` (12 parallel-set rows), `cost_ledger` (6 lines + Total) |
| `design_basis.md` | Fenced ```json block with all 7 required keys (codes_of_record, environment, sources, voltage_drop, cost, duct_assignment, mutual_heating_rise_k) + engineering prose |
| `constraint_register.xlsx` | 82 requirement rows, exact 9-column header, HARD/SOFT kinds, one requirement per row |

### Key Verified Engineering Results

- **Installed cost:** $153,298.33 — independently recomputed from CSV selections at project unit prices; matches declared `total_usd` exactly (diff = 0.00)
- **Campus quantity break:** 6% deduction applied (40,888 ft ≥ 38,000 ft threshold)
- **Hard constraints:** 0 violations across 194 checks (ampacity, voltage drop, parallel-size, sets≤6, EGC, material rule, standardization, tray fill)
- **Voltage drop:** All feeders ≤3%, all branches own ≤3% and total ≤5%; fire pump F-03 meets NFPA 695 (15% LRA / 5% FLC). B-17 at 4.93% total is the binding branch.
- **Distinct large sizes:** 5 (4/0, 300 kcmil, 400 kcmil, 500 kcmil, 600 kcmil) — at the EDS-26 limit
- **Tray CT-R1 fill:** 13.87 in OD sum ≤ 16.2 in limit
- **Duct assignment:** SE-1 → D1,D3,D5,D7,D9,D10 (6 sets); F-10 → D2,D4; F-05 → E1,E2,E3; reserved ducts D11/D12, E4 untouched
- **Service entrance:** CU 500 kcmil ×6 (ampacity 2,418 A ≥ 2,000 A; SE-1 held copper because AL's higher resistance violates downstream VD at the chain start)
- **Codes of record:** NFPA 70 2023 + IBC 2024 adopted via UFC 1-200-01; UFC 3-520-01 and EDS-26 Rev 4 govern installation; most-restrictive-rule precedence
- **Ampacity basis:** Engineered calculation — Neher-McGrath for duct banks, Cascadia heat-balance for raceway/free-air — permitted under NFPA 70 Art. 310 / EDS-26 5.1; termination 75 °C tables govern duct-bank circuits

### Optimization Path
Started from a greedy pool search (~$162,993), then hand-optimized the forced selection: SE-1 → CU 500×6, F-09 → AL 300, F-11 → AL 1, B-11/B-12 → AL 2, reaching the final $153,298.33 while keeping all 25 hard families satisfied and 4 distinct large sizes → 5 (still within limit).