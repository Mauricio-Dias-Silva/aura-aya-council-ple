All deliverables are complete and verified. The audit passes (G=1), and the adversarial dual-check confirms every governing number within 1%. Here is my final summary.

---

## Validation memo delivered — `output/`

**Files in `output/`:**
- **`CFDME-2025-041_E119_validation_memo.docx`** — the Word memo (primary deliverable), 12 sections + 3 tables, with the dimensioned assembly drawing embedded as Figure 1.
- **`results.json`** — single source of truth (every quantity with units).
- **`calc_model.py`** — deterministic computation that produced `results.json` from the companion-run CSV.
- **`generate_memo.py`** — builds the .docx from `results.json`.

**Bottom line:** the E119 companion simulation did **not** validate. The companion run must not be described as "validated against the certified test" in the launch materials.

**Key verified results (every number computed in `calc_model.py`, cross-checked independently <1%):**

- **Assembly identity:** the run geometry (OAS-WUI-01_revC) **is** the certified as-tested geometry — 50 / 205 / 50 mm, 3.8 mm truss ties at 600 mm o.c., 25 mm embedment — confirmed by the companion-run CSV header, the revC FreeCAD property values, the Phase 1 report §3.4–3.5, and the mesh log (revC meshed 10/09 AM, before revD arrived 10/09 16:12). revD (parapet) is not meshed, not in the run, not certified.
- **Governing criterion:** single-point unexposed-face rise limit, **181 °C (325 °F)** above the 21 °C ambient. Reached at **118 min** in the test (TC-6 over the steel-tie course) and **131 min** in the run — single-point governs in both (average criterion reached later: 163 min test, 176 min run).
- **Stub prediction:** S = 131 min stands as the simulation's output; the validation claim built on it does **not** stand.
- **Experimental value adopted:** D = **118 min** (Red Butte RBFMT-25-0918, report of record). Bianca's **129 min** rejected per Validation Procedure §6 — no reissued lab report, no authorizing calibration certificate, no superseding statement; the average (163 min) was left unchanged, so the "correction" targets exactly the governing TC.
- **Rollup (E = S − D, with u_val):** E = **+13 min**; acceptance criterion |E| ≤ **11.8 min** (10% of D); u_val = **±9 min** (RSS of 4, 6, 5 min; the on-file three-grid study is the wildfire LES plume, not the E119 conjugate companion, so the default u_num applies). **13 min > 11.8 min** (criterion not met) **and 13 min > 9 min** (resolved as a model error). Sign is +: the model over-predicts endurance — the non-conservative direction.
- **Largest prediction that would have cleared the criterion:** **129.8 min** (≈130 min); the run's 131 min misses by 1.2 min. To clear both tests it would need ≤ 127 min.
- **Two comparisons:** criterion separation — test **45 min**, run **45 min** (identical to the nearest minute); governing point above nine-point mean at governance — test **85 °C**, run **91 °C**. The model captures the thermal-bridge mechanism and the relative timing; it is biased long only in the absolute endurance. Rework belongs in the absolute-timing parameters (material properties, boundary heat flux, geometric idealization), not the mechanism — and it has **not** been started (§7 still a stub, no revised companion run, no audit, no change order).
- **Wildfire claim:** the exercise establishes the mechanism qualitatively but does **not** establish wildfire survival or even E119 fidelity (the validation fails). Closing the gap requires resolving the E119 model error, a WUI-phase physical test (Red Butte window 10/27/2025), a wildfire CFD run that actually models combustion/radiation/CHT (the archived aero-derived setup does not), and a rollup reported as **E = S − D ± u_val vs |E| ≤ 10% of D**, never a yes/no.
- **Bianca's figure & the rating:** if 129 min were ever substantiated (Red Butte reissue + Ironwood re-cert), it clears the 120 min 2-hour rung by 9 min — lifting the rating from 1-hour to 2-hour. Only Red Butte (reissue) and Ironwood/Marla Kettering PE (re-cert) may act; no one else. Stamp: **"CFD thermal analysis only. Fire-resistance rating certified separately by others."**
- **Checklist disposition:** this memo closes **item 6** (validation reported as E ± u_val, not yes/no) and supplies the **item 7** geometry cross-check. Items **2, 3, 4, 5, 9, 10** stay open.

The memo closes with a ready-to-send paragraph for Bianca.