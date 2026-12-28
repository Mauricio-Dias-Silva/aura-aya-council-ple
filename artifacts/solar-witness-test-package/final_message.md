All work is complete and verified. Final summary follows.

---

## Municipal Witness-Test Scope & Scheduling Package — Complete

**Delivered file (filed in the Program Office's municipal commissioning folder in the document store):**
`/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` (6,451 bytes, Word/.docx, verified by `list_files` sitting alongside the six `Checklist_*.pdf` files; passed `audit_deliverables` with `ok=True`). A byte-identical local copy is at `/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx`.

**Record date:** 07/14/2025 (before the 08/15/2025 Alleron Municipal League response).

### 1. Batch scope (as of 07/14/2025)
OpenProject case #45 records that **Tresbay Community Center withdrew its request on 07/09/2025 — out of the batch.** The other five arrays show no hold or withdrawal, so they remain in scope:
**In scope:** Cravenwood High, Darnwick Elementary, Holcott Public Library, Lockmere Middle, Marden Falls WRF. **Out:** Tresbay Community Center.

### 2. Certified Equipment List carriage (current edition CEL-2025-Q2, pub. 04/30/2025; sole reference per ENG-PRC-014 §3)
| Array | Installed PCE | Call | Basis |
|---|---|---|---|
| Cravenwood High | Solmery Power SM-215K-3P | **CARRIED** | Inverters tab, 215 kW, UL 1741-SB, eff 11/18/2024 |
| Darnwick Elementary | Arvexa PV-750 | **NOT CARRIED** | No Arvexa entry on any CEL edition |
| Holcott Public Library | Selvix SV-720 | **NOT CARRIED** | Carried only on superseded CEL-2024-Q4; removed in CEL-2025-Q2 (corollaries 3–5) |
| Lockmere Middle | Torvane Electric TE-180K (4) | **CARRIED** | Inverters tab, 180 kW, UL 1741-SB, eff 12/09/2024 |
| Marden Falls WRF | Solmery Power SM-245K-3P (4) | **CARRIED** | Inverters tab, 245 kW, UL 1741-SB, eff 01/27/2025 |

### 3. Witness-test package (issued for the two NOT-CARRIED arrays: Darnwick, Holcott)
- **Tests & basis:** protective-function trip tests (27/59/81U/81O/25/32), anti-islanding, voltage/frequency ride-through (IEEE 1547-2018 Category II), reconnection logic — per ENG-PRC-014 §4.2, IEEE 1547.1, DIS-01 Rev 4 §6.
- **Performed by:** customer/commissioning agent (test plan, calibrated instruments, qualified personnel); field engineer M. Halbrook, P.E. (AFE-1042).
- **Witnessed by:** an Alleniom Utilities witness engineer (ENG-PRC-014 §4.3).
- **On file first:** completed checklist marked "witness test required" with CEL edition + not-carried finding; manufacturer UL 1741(-SB) evidence; test plan + instrument cal certs + personnel roster; scheduling correspondence. **After:** witness engineer's signed test record.
- **PTO gate:** also requires live RTU/SCADA telemetry (TCS-02 §5); Darnwick (RTU pending 08/2025) and Holcott (pending 03/2026) lack it — no interim/provisional/partial/conditional energization (TCS-02 §5; OG-17 §5).

### 4. SOC release determination (07/14/2025)
**Zero arrays can be asked of the SOC for release** — no candidate has both live telemetry (TCS-02 §5) and a witness-test/waiver disposition on file (ENG-PRC-014 §4.3); the SOC PTO-Hold Log refuses early/provisional/partial/conditional requests. Lockmere & Marden Falls have live telemetry but await the signed waiver disposition from Standards Engineering; Cravenwood/Darnwick/Holcott await RTU delivery. Held-by-SOC population (none releasable) and the OG-17 forward-look (one uncommitted 08/2025 RTU+recloser set → City of Elmsworth Northside WTP; Rowan Hill at risk on the 09/30/2025 deadline) are recorded.

### 5. Case tracking & closure (verified in OpenProject)
- Scheduling item **#47** — Darnwick Elementary (Arvexa PV-750), and **#48** — Holcott Public Library (Selvix SV-720), both logged as Tasks under case #45 (assignee Evan Solberg; 07/14→08/15/2025), each with the full witness-test scope.
- Batch determination recorded on case #45 (comment); #47/#48 linked to it.
- Agreement check: two not-carried arrays ↔ two scheduling items (one-to-one). **Case #45 is CLOSED** (done_ratio 100).

### 6. Reservation
The waiver disposition itself is reserved to Standards Engineering and was not made in this package.