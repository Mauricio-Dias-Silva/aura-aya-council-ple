## Final Summary

### Deliverable

**`/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip`** — verified by `audit_deliverables` (G=1, all 4 files non-empty). Contains 4 files at root:

| File | Contents |
|------|----------|
| `deck_design.xlsx` | Sheets: Zones, DesignBasis, Drifts, CalcSummary, Diaphragm, BOM |
| `roof_deck_plan.dxf` | Layers S-DECK-ZONE (LWPOLYLINEs), S-DECK-TEXT, S-FRAMING, S-OPENING; feet, grid coords |
| `constraint_register.xlsx` | Sheet Register, 46 rows citing EOR-DC-RD-01 Rev2, SNOW-2026-014, LAT-2026-003, NORDECK, UFC |
| `design_basis.md` | Narrative: governing docs, snow/seismic/wind bases, diaphragm analysis, zoning |

### Design (3 zones, 7 rectangles, 2 gages, 2 patterns)

| Zone | Gage | Pattern | Sidelap | Rectangles |
|------|------|---------|---------|------------|
| Z1 | 18 ga | 36/9 | 5 SCREW-10/span | East edge (222–240, full height) + SW & NW corners |
| Z2 | 18 ga | 36/7 | 3 SCREW-10/span | Interior (18–222, 18–162) + north perimeter (18–222, 162–180) |
| Z3 | 20 ga | 36/7 | 3 SCREW-10/span | South perimeter (18–222, 0–18) + west perimeter (0–18, 18–162) |

### Key verified engineering results

**Design basis:** PG=63 psf, Pf=43.66 psf, γ=22.19 pcf, Lr=20 psf, qh=29.93 psf, SDS=0.44, Ie=1.25, R=3.25, Ω=2.0, Cs=0.16923, W=26.73 psf, Fpx=195.4 kip, Wind_X=118 kip, Wind_Y=152 kip.

**Drifts (peak surcharge):** MEP-PH-1 W = 104.3 psf, SCR-N S = 89.5 psf, Parapet N = 34.0 psf, RTU-1 E = 98.2 psf.

**Diaphragm (FEM, semi-rigid, all within limits):**
- Max shear 978 plf < Z1 capacity 1226 plf; max deflection 1.353 in < 1.60 in limit
- Chord force 32.6 kip < 38.0 kip splice; collector 27.5 kip unamplified (55.0 amplified) < 58.0 kip splice
- Regularisation < 0.5% in all cases (load path valid)
- Classified **semi-rigid** (max defl 1.353 in < 2× avg storey drift 1.604 in)

**CalcSummary:** All zones pass — Z1 gravity 161/176 psf, shear 978/1226 plf, uplift 101.2/126 psf; Z2 gravity 161/176 psf, shear 635/743 plf; Z3 gravity 127/130 psf, shear 485/585 plf, uplift 74.2/76.1 psf.

**BOM:** 18 ga 35,928 sf, 20 ga 6,264 sf, 16,840 support fasteners, 7,464 sidelap connectors. Installed cost ≈ $228,838.