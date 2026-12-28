The submission is complete and verified. All 7 files are in `output/submission.zip`, audit passes (G=1), and every critical self-check passes.

## Final Deliverable Summary

**`/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip`** — 7 files, audit-verified (G=1):

### Files
1. **flush_plan.csv** (52 rows) — one row per circuit×stage. 8 circuits across stages INITIAL_FLUSH → CHEM_CLEAN → DRAIN_RINSE → PASSIVATE → HOLD → FINAL_FILL, plus HYDRO retest rows only for the four circuits lacking an accepted test chart on file (C3, C5, C6, C7).
2. **chemistry_plan.csv** (40 rows) — cleaner (CL-100 / CL-210), dispersant (PD-45), passivation inhibitor (MO-500 molybdate or PS-330 polysilicate), copper azole (TA-90) on copper-bearing circuits, and maintenance top-up at FINAL_FILL.
3. **acceptance_matrix.csv** (136 rows) — flush velocity, cleanliness, rinse endpoint (conductivity ≤1.10× makeup, pH 7.5–8.5, clarity), passivation residual, discharge limits, and turnover gates, each cited to UFC 3-230-13 clause/table.
4. **schedule.csv** (128 rows) — water-paced sequential programme; hydro retests first (0–8 h), active work to ~291 h, clustered final fills at days 25–26; max daily draw 86,889 gal.
5. **resources.json** — skid assignment, water/discharge/power profiles, 6 chemical orders (all ordered before mobilisation, order_by_day −21…−7), cost breakdown totalling **$89,140.57**.
6. **constraint_register.csv** (58 rows) — every applied requirement cited to the real governing document (23 25 16, 23 21 16, UFC 3-230-13, UFC 3-230-02A, RFI-031, VD-06, etc.); no row cites the cancelled UFC 3-240-13FN.
7. **MOP.md** — execution narrative + design basis with per-circuit governing constraint and margin, conflicts resolved, defects found, and a HazCom/safety section.

### Key verified engineering results
- **Hydrostatic**: 127.5 psig (1.5×85); C1/C2/C4/C8 accepted on file (no row), C3/C5/C6/C7 retested (charts missing).
- **Flush flows / skid head**: all circuits verified DCR<1.0 with margin; FS-1200-A serves C1–C6, FS-600-A serves C7–C8. Governing head margins 0.26–0.74.
- **Rinse**: 8–11 displacements to reach conductivity ≤1.10× makeup (350 µS/cm assumed from scanned SW-02); rinse margins 0.05–0.058.
- **Passivation**: molybdate 50 ppm (C1–C5, C7) / polysilicate 45 ppm (C6, C8) for galvanised; copper azole 10 ppm on C4–C7; film hold 14–21 d (clustered, each circuit within band).
- **Discharge**: all effluent to MH-14 per RFI-031; Cu/Zn-bearing spent cleaner hauled (SW-03 local limits); C1 rinse hauled to keep sewer 507,290 gal < 540,000 cap (margin 0.061).
- **Power**: every tie-in within panel capacity (margins 0.17–0.75).
- **Schedule**: 26.3 d, within TM-4 day-47 turnover; max daily water 86,889 gal < 92,000 cap (margin 0.056); single crew, 2 skids.