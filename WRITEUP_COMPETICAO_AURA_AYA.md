# AURA-AYA Council (`aura-aya-council`) — Competition Writeup Draft

## Summary
**AURA-AYA Council** is an open-source (Apache 2.0), zero-extra-dependency autonomous agent harness built for **Google — Agent Harness on Physical-Engineering's Last Exam (PLE)**.

Rather than relying purely on prompt wording, the harness enforces **deterministic engineering guardrails outside the LLM**:
1. **Single-Call Workspace Intelligence (`index_workspace`)** — Linux-safe stdlib indexer that maps `*/output/` directories, template JSON schemas (`design_record.json`), CSV headers, Python symbols, and cross-referenced engineering standards (`ASCE`, `NFPA`, `NEC`, `ASHRAE`, `IBC`, `ACI`, `AISC`, `ASTM`, `E119`, `IEEE`, `ANSI`) on step 1.
2. **Hardened Deliverable Verification (`audit_deliverables` + `runtime_gate.py`)** — Validates existence, non-zero size, ZIP CRC, raw `project/`/`input/` contamination, JSON syntax with `NaN`/`Infinity` rejection, CSV column rectangularity, Python syntax (`py_compile`), optional IFC schema parsing (`ifcopenshell`), unfinished placeholders (`TODO`/`TBD`/`FIXME`/`XXX`), and imperial-vs-metric unit consistency without explicit conversion factors.
3. **Automatic Runtime Post-Turn Repair Gate (`serve.py`)** — After each run ends, `serve.py` executes the container-side audit directly via `session.exec(...)` (independent of LLM cooperation). If any hard error is detected—or if the agent exits with an empty/short answer—it automatically resumes the conversation with the exact machine-verified error list so the model repairs deliverables before finishing.
4. **Domain Physics Gate (`verify_domain.py`), Monotonic `O'` Ratchet & Adversarial Dual-Check** — Enforces the official PLE scoring formula (`s = 0.4p + 0.6*G*O'`): checks 3D AABB clearances, structural DCR ≤ 1.0, ASCE 7-22 LRFD combos, MEP graph connectivity, accepts candidate improvements ONLY when `G = 1` AND objective strictly improves (`ratchet`), and cross-checks primary vs independent secondary math (`dual_check`, `rel_tol = 0.01`).
5. **Rule 0 (Save-Early & Iterate) + Single Source of Truth** — Mandates writing valid initial deliverables early, computing all physics/geometry in `calc_model.py` into a single `results.json`, generating memos/tables/drawings from that JSON, and visually inspecting rendered PDF/PNG outputs via `read_file`.

## Configuration
- **Model:** `google-cloud/gemini-4-argon` (`AGY_EFFORT: "high"`)
- **Dependencies:** Python stdlib + `websockets==15.0.1` (exact starter-kit footprint; zero Win32 or fragile native deps).
- **Local Verification:** `python test_harness.py` (`17/17 OK`) validates wiring, schema parity, failure-injected container audits (`ZIP`/`JSON`/`NaN`/`XLSX` `#REF!`/`PDF`/`DXF`/`PNG`/`MISSING_TEMPLATE_KEYS`), synthetic workspace indexing, 3D AABB clash, DCR, ASCE 7-22, graph connectivity, `O'` monotonic ratchet, and adversarial dual-check.

## Reproducibility
```bash
# 1. Run local deterministic harness tests
python test_harness.py

# 2. Validate with the official PLE starter kit
uv run python -m kit check /path/to/aura-aya-council-ple

# 3. Evaluate on public dev tasks
uv run python eval/run.py /path/to/aura-aya-council-ple --artifacts
```

## Pending Before Final Submission
- Run official `google-cloud/gemini-4-argon` vs `google-cloud/claude-opus-5-5` A/B benchmark across the public dev tasks and fill in measured reward/latency table here before posting the final Kaggle writeup.
