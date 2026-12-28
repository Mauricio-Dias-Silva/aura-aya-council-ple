The deliverable is complete, verified, and saved at the exact required path. Here is the summary.

## Deliverables

- **`/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx`** (14,048 bytes) — the finished Materials Acceptance Record, built from the house template `Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx`. All template keys (headings 1–5, To/From/Date/Subject, signature block) are preserved; all italic placeholder text was removed and replaced with content; three data tables inserted. Passed `audit_deliverables` (exit 0) and is a valid OOXML package.
- **`/filesystem/results.json`** — single source of truth (all computed quantities + units, finite-valid). Passed audit.
- **`/filesystem/calc_model.py`** — deterministic computation that produced results.json.

## Key verified engineering results

**Acceptance basis (Spec 31 20 00, Rev.3):**
- Article 3.4.B, evaluated against **ASTM D1557 Method C** on the material actually placed (Articles 1.2, 1.4.C, 2.1.D, 3.4.D, 3.7). ASTM D698 is "for historical borrow characterization only; not the acceptance basis."
- **Governing Proctor:** Vantree VMT-25-0918-P04 (09/18/2025), Larchwood Pit structural fill (SM/SW-SM, 9.4% passing #200, non-plastic) → **γd,max = 128.4 pcf, wopt = 9.2%**. This report expressly supersedes earlier Proctor results.
- **Limits produced:** minimum dry density **≥ 122.0 pcf** (95% of 128.4); moisture **8.2% to 11.2%** (wopt −1% to +2%); both criteria independently at each test location (Art. 3.4.D); test method ASTM D6938; frequency 1 per 5,000 sf/lift, min 3/lift.
- **What establishes the basis for this fill:** the Contractor's placement log (RB-FPR-BA-2026, Cover & Note 5) independently records the same governing Proctor and identifies the borrow (stockpile north of Block C / Larchwood Pit, approved per RFI 079); the D1557 report states it is the acceptance basis and supersedes earlier results; the characterized material matches the placed fill.

**The deficiency:** Field Density Report SF-26-0708 evaluated percent compaction against the **wrong reference** — ASTM D698 Method A (118.6 pcf / 12.1%), Vantree VMT-2024-0403-P1B (04/03/2024), a Phase 1 characterization of a *different material* (Wexford Ridge silty clay, CL-ML, 68% passing #200, PI = 11 — not compliant structural fill). It also concluded "accepted for density" — density-only acceptance, which Article 3.4.D expressly forbids, and it omitted the moisture deviation and per-test disposition required by Article 3.7.B.

**Testing vs. results:**
- Field testing was procedurally adequate (ASTM D6938 direct transmission, calibrated Troxler gauge, standard-count checked, 4 tests vs. 3 required for 11,400 sf → frequency met, report within 24 h, raw data recorded). The raw data is sufficient to make the determination; the report's conclusion is not.
- **Re-evaluation against the governing D1557 denominators** (dual-checked two independent paths, agreement within 0.03%):

| Test | Grid | Dry density | Moisture | % Comp (D1557) | Moist. dev | Density | Moisture | Disposition |
|------|------|-----------|----------|----------------|-----------|---------|----------|-------------|
| FD-14 | B-3 | 124.8 | 6.1 | 97.2 | −3.1 | PASS | FAIL | REJECT |
| FD-15 | D-5 | 123.5 | 9.8 | 96.2 | +0.6 | PASS | PASS | ACCEPT |
| FD-16 | F-4 | 122.9 | 10.4 | 95.7 | +1.2 | PASS | PASS | ACCEPT |
| FD-17 | G-2 | 126.1 | 5.8 | 98.2 | −3.4 | PASS | FAIL | REJECT |

- Adversarial cross-check: even against the report's own (wrong) D698 reference (window 11.1–14.1%), all four moistures (5.8–10.4%) fall below the window — so the report's "all PASS" is unsupported on any basis.

**Determination: REJECTED.** Lift 6 is not accepted as placed and reported. All four pass density, but FD-14 and FD-17 fail the moisture criterion (too dry); two of four locations are non-conforming, and isolated failures may not be averaged (Art. 3.4.C.3, 3.4.D).

**What must be in hand before anything is built on this fill:** rework (scarify, moisture-condition to 8.2–11.2%, recompact) and retest the FD-14 and FD-17 areas against the D1557 denominators; a corrected/supplementary field density report evaluated against D1557 with moisture deviation and per-test disposition; confirmation that Lifts 1–5 (FDR-BA-01 to 05) used the correct D1557 denominators; written Thelbridge acceptance of the completed fill; the 07/22/2026 permanent-work hold-point for work on this fill is not released until complete; protect the fill per Article 3.8. This closes Verification Register Item 054 with a REJECTED determination (record dated 16 July 2026, before the 07/20/2026 deadline); re-acceptance requires a subsequent record after rework/retest.