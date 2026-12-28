The final pre-exit audit passes (all 7 files, exit 0). The submission is complete, verified, and packaged.

## Summary of deliverables

All six files are written to `/filesystem/field_eng__constructability_4d__blind/output/` and packaged in `submission.zip` (zip confirmed current with the loose files, 6 entries, audit G=1).

**Engineering model (single source of truth: `calc_model.py` → deliverables).** Every number is computed deterministically from the corpus; an independent re-checker (`verify_self.py`) recomputes each declared value against the stated tolerances — **0 errors, 0 violations**.

**`construction_sequence.csv`** — 294 rows, one per issued activity (all `activity_id`s carried). `duration_days` = issued; `finish_day = start_day + duration_days` exactly. Block-based resource-constrained schedule (LST-priority SGS, ratcheted 201→199→197 days). Respects every issued dependency, the added strike lag (STRK ≥ POUR finish + mix early-strike age), and one-zone-lift-per-zone. Peak usage (recomputed independently): crane 9.73/10 h, gangs 7/8, yard 3590/3600 sf, scaffold face 50/120 ft, laydown 13/16 units, stair cores 1/1 — all within limits, finish day 197 ≤ 250.

**`stability_check.csv`** — 42 rows (one per zone-lift), all `temporary_bracing`, `verdict=pass`, `capacity_lb = ⌈demand/4000⌉×4000 ≥ demand` (demand = max of 12 psf wind and 2% vertical), DCR ≤ 0.99.

**`occupancy_report.csv`** — 42 rows; `occupied_from/to` from the programme's first/last activity, `shored_from/to` = SHOR start to reshore removal (POUR finish + 28), `crane_hours_total` = sum of issued crane hours (within 0.02 h), `laydown_units` exact.

**`temporary_works.json`** — 42 zone-lifts with shoring (SP-16, design load per post ≤ 6000 lb at the chosen grid), reshore (RS-16, 8 ft, installed at strike, removed at 28-day full strength), scaffold (SF-3 light/medium, SF-5 heavy; 4× duty load via PL-95; ties at the closest member to 4:1 repeated every 20/26 ft; guardrail 42 in; mudsill bearing ≤ 2000 psf; attachable-ladder access; guardrail fall protection), bracing, and crane (rated capacity ≥ heaviest pick at the centroid radius ≤ 140 ft, Option 3 with 10 ft Table A approach, demarcated radius ≤ 145 ft).

**`constraint_register.csv`** — 88 rows covering all 31 TWP-09 rev C parameters (correct values), mix early-strike/full-strength ages, shoring/scaffold/crane catalogue limits, and the applied 29 CFR 1926.451/.703/.250/.34/.1408 clauses (every cited clause verified to exist). Superseded rev B and out-of-scope MS-14 are excluded.

**`method_note.md`** — 559 words: governing document (TWP-09 rev C over rev B/MS-14), the early-strike-with-reshore method, the zone-governing constraints (occupied L2 bands A-C → protective deck/medium; bands E-G → heavy crane-bucket; stair cores ≤ 1 shored), and the capacity margins applied. LivingBIM/CC BY 4.0 attribution included.