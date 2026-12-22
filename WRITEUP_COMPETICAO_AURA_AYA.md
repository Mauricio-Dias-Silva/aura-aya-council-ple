# AURA-AYA Council (`aura-aya-council`) — Competition Writeup Draft

## Summary
**AURA-AYA Council** is an open-source (Apache 2.0), zero-extra-dependency autonomous agent harness built for **Google — Agent Harness on Physical-Engineering's Last Exam (PLE)**.

Rather than relying purely on prompt wording, the harness enforces **deterministic engineering guardrails outside the LLM**:
1. **Single-Call Workspace Intelligence (`index_workspace`)** — Linux-safe stdlib indexer that maps `*/output/` directories, template JSON schemas (`design_record.json`), CSV headers, Python symbols, and cross-referenced engineering standards (`ASCE`, `NFPA`, `NEC`, `ASHRAE`, `IBC`, `ACI`, `AISC`, `ASTM`, `E119`, `IEEE`, `ANSI`) on step 1.
2. **Hardened Deliverable Verification (`audit_deliverables` + `runtime_gate.py`)** — Validates existence, non-zero size, ZIP CRC, raw `project/`/`input/` contamination, JSON syntax with `NaN`/`Infinity` rejection, CSV column rectangularity, Python syntax (`py_compile`), optional IFC schema parsing (`ifcopenshell`), unfinished placeholders (`TODO`/`TBD`/`FIXME`/`XXX`), and imperial-vs-metric unit consistency without explicit conversion factors.
3. **Automatic Runtime Post-Turn Repair Gate (`serve.py`)** — After each run ends, `serve.py` executes the container-side audit directly via `session.exec(...)` (independent of LLM cooperation). If any hard error is detected—or if the agent exits with an empty/short answer—it automatically resumes the conversation with the exact machine-verified error list so the model repairs deliverables before finishing.
4. **Rule 0 (Save-Early & Iterate) + Single Source of Truth** — Mandates writing valid initial deliverables early, computing all physics/geometry in `calc_model.py` into a single `results.json`, generating memos/tables/drawings from that JSON, and visually inspecting rendered PDF/PNG outputs via `read_file`.

## Configuration
- **Model:** `google-cloud/gemini-4-argon` (`AGY_EFFORT: "high"`)
- **Dependencies:** Python stdlib + `websockets==15.0.1` (exact starter-kit footprint; zero Win32 or fragile native deps).
- **Local Verification:** `python test_harness.py` validates wiring, schema parity, failure-injected container audits, and synthetic workspace indexing.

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
