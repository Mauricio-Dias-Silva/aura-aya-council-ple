Both deliverables are complete and verified. The OpenProject work package #47 is confirmed in the "DER Program Backlog Review" project (id 3) with the full description intact, status New, type Task, dated 2025-07-14 → 2025-07-29.

All gates are green (G = 1): `audit_deliverables` exit 0 (4/4 non-empty, valid docx zip), `verify_domain` dual_check ok=true with zero mismatches, and an independent adversarial re-derivation from the source PDFs/spreadsheets confirms the governing numbers (inverter aggregate 2,300 kW by two methods, 0.000% disagreement; date deltas 5/15 days; the AHJ final inspection as the sole backfeed blocker).

## Summary of deliverables and verified engineering results

**1. Word reply letter — `/filesystem/Halbray_Backfeed_Reply.docx`** (dated July 14, 2025, signed by S. Rennick, Commissioning Coordinator, DER Program Office).

**Plain determination:** As the record stands on 07/14/2025, Alleniom **cannot yet confirm July 29, 2025**. The pre-PTO backfeed is supportable on its merits, and nothing on the utility/program side in these records stands in the way — but one item does.

**The one thing standing in the way, and what it rests on:** the **Kelloway Township final electrical inspection and final approval under permit EP-25-0418**, booked for **July 24, 2025** and not yet performed. The permit (issued 05/12/2025 by Inspector Graham Telford, under NFPA 70-2023 / Township Ordinance 2024-03) states expressly: *"No permitted work shall be energized before final approval."* The backfeed energizes permitted work — the 2,500 kVA step-up transformer and the ac collection system — which fall within the permit's scope, so final approval is a hard precondition. The 07/24 inspection leaves **5 calendar days** of headroom before 07/29, so the date is achievable if the inspection passes and the Building Department issues final approval in that window.

**What has to be done, and by whom, before 07/29/2025:**
- **Tamsworth Electrical Constructors Inc.** (permit holder, Lic. #EC-11847) — complete the 07/24 final inspection with the Kelloway Building Department and obtain final approval.
- **Kelloway Township Building Department** (G. Telford) — perform the inspection and issue final approval.
- **Halbray Community Solar LP** (Ms. Strathe) — forward the final approval to Alleniom DER Program Office (Commissioning); keep the inverters disabled throughout the backfeed.
- **Alleniom DER Program Office (Commissioning)** — on receipt, confirm the backfeed date; Distribution Operations then switches under its own order.

**Already in order (so not blockers):** ISA-Halbray-Field-Site-3 executed 11/18/2024 (pre-PTO backfeed term); customer's written request received 07/09/2025; construction complete 07/03/2025 with records consistent with permit/ISA (4 skids × 575 kW = 2,300 kW); RTU end-to-end test accepted 07/02/2025; POI recloser settings issued 06/16/2025 and site acceptance accepted 07/07/2025; revenue meter RM-0002 set 07/08/2025; inverter CEL check clean (Nordreem NG-XT-225 ×8 and NG-XT-125 ×4 listed in the body of CEL-2025-Q2). The witness-test/waiver determination (ENG-PRC-014) and the SOC live-telemetry confirmation (TCS-02 §5) are **PTO gates, not backfeed gates**, so they do not stand in the way of 07/29.

**Items explicitly placed outside this letter (under separate review):** the RTU and POI recloser; the recloser settings and protection coordination study; the backfeed switching (Distribution Operations); the site queue position; and the system impact study and its conditions.

**2. OpenProject work package #47** in the **"DER Program Backlog Review"** project (id 3) — *"Halbray Field Solar Site 3 (PXA-2024-0002): settle Kelloway final approval (EP-25-0418) before pre-PTO backfeed"* (Task, New, 2025-07-14 → 2025-07-29). Its description accounts for the site by name, application number, current posture, and next required action per Backlog Review Directive DIR-2025-0627, and lists exactly what Halbray has to settle before the backfeed (the Kelloway final approval) with the responsible parties.

**Supporting single-source-of-truth artifacts:** `calc_model.py` → `results.json` (all dates/statuses/capacity computed deterministically), `generate_letter.py` and `gen_wp_description.py` (deliverables generated from `results.json`), and `work_package_description.md`.