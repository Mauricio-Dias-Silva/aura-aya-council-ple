All deliverables pass the final audit. The technical note is complete and verified. Here is my summary.

---

## Delivered

**`/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx`** — a Word technical note on the firm's letterhead, signed by the reviewer (Marguerite Falk, PE, AZ PE #42798) and dated 10/10/2025, with the stamp block and stamp boundary language ("CFD thermal analysis only. Fire-resistance rating certified separately by others."). Supporting files: `calc_model.py` (deterministic calculation model) and `results.json` (structured single source of truth).

## Key verified engineering results

**Residual plateau (Section 1).** The plume should show f = 0.87 Hz (T = 1.15 s) per the Cetegen–Ahmed relation (f = 1.5·D⁻¹ᐟ², D = 3.0 m). Attempt 3 showed probe oscillation at ~1.15 s (~40 K peak-to-peak on T, ~2.4 m/s on Uz). Closeness: **0.41 %** — at two-decimal precision they match exactly.

**Steady solution (Section 2).** No — the Modeling Standard §4 is explicit: no time-invariant flow field exists. The residual plateau is a physical limit cycle at the puffing frequency, not a numerical artefact.

**Authorized time-control block (Section 4).** Governed by the firm's reference fireFoam transient controlDict, at the limits the standard allows: endTime = **31.09 s** (shortest: 8.00 s startup + 20 × 1.1547 s), writeInterval = **0.0462 s** (largest: T/25, exactly 25 samples/period), maxDeltaT = 0.01 s (case-specific ceiling, reference-dictionary value). Nine entries differ from Mulshi's delivered block (Section 5).

**Mesh and verification (Section 6).** Attempt 3 ran on the production fine mesh (11,214,862 cells, conjugate multi-region). Verification covers D*/dx = 7.52 (band 5–10) and Pope resolved-TKE = 0.84 (≥ 0.80) on the study's fine grid. It does not cover the production mesh directly, Pope on the production mesh, or the conjugate heat-transfer setup.

**Cost (Section 8).** On the Falk projection basis (rate = 5.75 h / 40.0 s = 0.143750 h/s): per authorized case **4 h 28 m**, full 6-case matrix **26 h 49 m**. The basis cannot be fully met (rate carried from the study's fluid-only fine grid to the production conjugate mesh; core count unverified; zero Courant margin at 0.90/0.9). The figure is a **lower-bound planning estimate**, not a firm cost.

**Attempt 3 (Section 9).** Consumed 6 h 41 m (64 cores, 424.3 CPU-hours, 800 iterations) — 1.50× one authorized case. The mesh, inlet, fire source, and solver stack are fully usable downstream; the steady RANS field is only marginally usable as an initial condition and does not save wall clock.

All numbers cross-checked via independent dual-check (every quantity within 1% agreement) and ratchet (exactly 25 samples/period, exactly 20 puffing periods — at the constraint boundary).