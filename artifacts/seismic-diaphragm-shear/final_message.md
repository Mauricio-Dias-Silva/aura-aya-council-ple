## Final Summary

**Deliverable:** `/filesystem/final_batch4__structural_task6_seismic_diaphragm_shear__blind/output/submission.zip` containing the five required files (no enclosing folder):
- `design_record.json` — machine-readable design (schema-complete per template keys)
- `diaphragm_plan.dxf` — two roof plan views (E-W and N-S loading) with required layers (DIAPHRAGM_SHEAR, WALL_FORCE, CHORD, COLLECTOR, DECK_ZONE, GRID, TITLE)
- `seismic_calculations.xlsx` — six sheets: WEIGHTS, BASE_SHEAR, DIAPHRAGM_FORCES, WALL_FORCES, PARAPET_ANCHORAGE, CHORD_FORCES
- `constraint_register.xlsx` — 46 cited requirements (document, clause, value, items bound)
- `design_basis.md` — narrative: SFRS choice, conflicts resolved, governing check per wall line, alternatives rejected, installed cost vs budget

**Computation:** All quantities derive from `calc_model.py` → `output/results.json` (single source of truth), then `gen_deliverables.py` regenerates the five files and the zip.

**Key verified engineering results (LRFD, envelope of flexible + rigid per DAP-2 §6.3, 100/30 combined per §6.4):**

| Item | Value |
|---|---|
| Site class / Risk cat / Ie / SDC | D / III / 1.25 / D (GEO-2026-071; OBD-CDDC-B §1.4) |
| SDS / SD1 / T / Cs | 0.44 / 0.24 / 0.243 s / 0.088 |
| W (effective) / V | 2270 kip / 200 kip |
| Fpx (min governs, 0.2 SDS Ie Wpx = 0.11 Wpx) | X: 159 kip (884 plf), Y: 179 kip (744 plf) |
| SFRS | Intermediate precast (UFC 3-301-01 Table 3-1 A.6): R=4, Omega0=2.0 (flex-diaphragm footnote b), Cd=4 |
| Wall anchorage (governing family all walls) | S/N: WA1@6 ft (DCR 0.90); W/E: WA2@10 ft (DCR 0.92) |
| Deck zones (12) | P1/P2/P3/P4 mix; max DCR 0.997 (Z6) |
| Chord/collector max DCR | 0.913 (DR-W/E drag struts, C2) |
| Base tie-down DCR | 0.48–0.79 (BA1) |
| Diaphragm deflection | X 0.89 in, Y 1.98 in ≤ 4 in (SDC-02 §7) |
| Story drift | X 0.073 in, Y 0.111 in ≤ 3.36 in (ASCE 7-22 Table 12.12-1) |
| Ax | 1.0 (no torsional irregularity) |
| **Installed cost** | **$289,342** (73% of $395,000 cap, PROC-114) |

**Verification:** `audit_deliverables` returned ok (6/6 non-empty, exit 0); `verify_domain` dcr check passed (40 items, max DCR 0.92 < 1.0). All hard capacity constraints satisfied; every governing hard requirement is in the constraint register.