The verification memo is complete, validated, and saved. Let me provide the final summary.

## Summary

I worked through **Item 051** (Geotechnical / Design — Block C spread-footing long-term settlement over the Stratum 2 CL clay) against the full Package A project record and issued the verification memo.

**Deliverable:** `/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx` — from Rahul Nimkar (Geotechnical Reviewer) to Adrian Vance (Project Engineer), cc Rachel Marlbeck, dated July 20, 2026. It keeps the template's five sections (Purpose; Documents Reviewed; Basis of Review; Findings; Conclusion and Recommendation) and signature block. Audit passed (`ok=True`, valid DOCX, no placeholder text).

**Single source of truth:** `calc_model.py` → `results.json`; all memo numbers were generated programmatically from those computed values.

**What I found (the governing engineering result):**
- **CB-GEO-007 Sheet 4 explicitly did NOT compute the long-term consolidation settlement** — it states verbatim "Not computed. Serviceability taken from the immediate settlement result on Sheet 3." This omits the very component the Geotechnical Investigation Report (§8.1, §9.1) and the Design Basis Memorandum (§7.3) require the EOR to compute.
- **Independent recomputation** with the project parameters (Cc=0.28, e₀=0.92, σ'₀=1,850 psf, σ'p=1,900 psf, H=18 ft, Δσ=900 psf) gives **primary consolidation Sc ≈ 5.42 in** (GIR §8.1 expression) / **5.12 in** (OCR-split) — both validated against the GIR's own published Table 8-1. This alone **exceeds the 1.0 in total tolerance (Spec 31 20 00 §3.6.A) by ~5×**; adding the EOR's 0.90 in immediate settlement gives **total ≈ 6.3 in**. The differential consolidation was also not computed (illustrative estimate ~1.2 in diagonal / ~0.48 in adjacent, at/above the 0.5 in / 30 ft criterion).
- **Monitoring correlation:** the 0.61 in (06/26/2026) is under partial construction load with an **increasing** round-to-round rate (0.03 → 0.06 in/14 d, concave-down, no deceleration); theoretical degree of consolidation ≈ 36% at 196 days with t₉₀ ≈ 4.5 yr — only a fraction of the ultimate has occurred. The reading gives false comfort; it corroborates, rather than resolves, the concern.
- **Spec 31 20 00 §3.6.B is triggered** (predicted settlement exceeds tolerance → EOR notified in writing, no additional load until a written disposition).

**Disposition: NOT VERIFIED (design review).** Item 051 cannot be closed as submitted.

**Required production before closure (and who):**
1. **Gregory Nash, PE — EOR, Calloway Braddock** must revise CB-GEO-007 to compute the long-term 1-D consolidation settlement (per-footing Δσ; secondary compression if warranted), add it to the immediate settlement, and reconcile total/differential against the §3.6 tolerances.
2. **Gregory Nash, PE — EOR** must issue the §3.6.B written disposition and evaluate/recommend a foundation remedy per GIR §9.1 (enlarge/combine footings, convert to a mat, or a deep-foundation/ground-improvement alternative — likely required given the ~5× exceedance).
3. **Rowan Bay Constructors** to continue 14-day monitoring (rate/limits reported immediately); trend review by Rahul Nimkar.
4. No additional permanent loading of the Block C footings until the EOR's revised analysis and disposition are issued (Adrian Vance to hold; Rowan Bay to comply).