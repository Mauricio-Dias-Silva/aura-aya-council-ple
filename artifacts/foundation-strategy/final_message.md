The submission is complete and verified. Here is my final summary.

## Cattail Run Phase 1 Foundation Strategy — Final Deliverable

**Output:** `/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip` (27,338 bytes, 6 files at archive root, audit passes `ok=True`).

### Files at archive root
1. **`foundation_geometry.json`** — BIM parameter file: project metadata, 6 pads (CR-P1…CR-P6), each with shared bearing depth (42 in frost) and 6 foundations (F1–F5 isolated, W1 wall). Per foundation: type, B/L, thickness, bearing stratum I, fc′, max w/cm, reinforcement ratio/bar/spacing, pier params, q_net, q_allow, top-of-pier stress, settlement, governing constraint.
2. **`ground_improvement_plan.json`** — ns=10, 30-in piers, 2 rigs serving {P1,P2} and {P6}, mob $80,000, 3 modulus tests ($28,500), per-improved-pad stiffness k (165/140/155 pci), treatment depths, total pier LF.
3. **`foundation_schedule.xlsx`** — 36 rows, one per foundation, all template columns.
4. **`foundation_feasibility_matrix.md`** — per pad × foundation: demand, bearing check, settlement, shear-wall sliding/overturning/uplift, governing constraint, spread-vs-improved decision with cost of **both** alternatives.
5. **`constraint_register.xlsx`** — 40 rows, 9 required columns, citing live documents/clauses (UFC 3-220-01, EM 1110-1-1905, EM 1110-1-2104, EM 1110-2-2502, GEC 13, Kettleridge KGS-26-0917, AHJ amendment, BOD Rev3); set-aside documents flagged neutral.
6. **`design_basis.md`** — opens with the required fenced ```json block (frost afi=556 F-days/42 in; per-pad governing constraint, decision, both costs; campus rigs=2, total $528,517, improved pads P1/P2/P6; rejected_criteria), followed by the narrative.

### Key verified engineering results (self-check FAILS=0)
- **Frost:** 42 in bearing depth all pads (AHJ amendment, 100-yr AFI 556 > 500 F-days; 1951-1980 value 416 set aside).
- **Bearing:** general bearing-capacity equation (Eq 1-1, Meyerhof factors), FS 3.0/3.5 per occupancy; groundwater correction (Eq 1-6) applied where GW is within the failure zone.
- **Settlement:** 2:1 layered elastic, 0.25-ft layers to max(4B, 40 ft); all ≤ 1.0 in; angular distortion ≤ 1/500 on every pad.
- **Shear-wall W1:** sliding FS ≥ 1.5, overturning e ≤ B/6, uplift 0.6(Wf+Wsoil+Pdead)/|Pup| ≥ 1.0 — all pass.
- **RC footings:** one-/two-way shear thickness, flexural ρ ≥ 0.0018, #4 min, spacing ≤ 12 in, cover/grid per BIM — all pass.
- **Concrete durability:** sulfate exposure S0/S1/S2 with max w/cm and fc′ per pad; S2 pads (P2,P6) require low-permeability concrete.
- **Aggregate piers:** qg ≤ 18,000 psf, area replacement ratio ≥ 0.33, treatment depth 8–25 ft — all pass.
- **Campus programme:** P1, P2, P6 improved (spread footings alone were infeasible/oversized); P3, P4, P5 spread-only (cheapest). 2 rigs (≤2 pads/rig), total repriced cost ≈ $528,517.