"""analyze_ple_run.py — Analisador Automático de Runs do PLE (zero dependências).

Lê `runs/aura-aya-council-*/` (ou `artifacts/manifest.json`) e resume:
- reward por tarefa e média geral
- taxa de entregáveis válidos vs vazios (72 bytes)
- uso das ferramentas MCP (index_workspace, verify_domain, audit_deliverables)
- ocorrências de EMERGENCY_SAVE / runtime_gate / phase escalation
- tokens consumidos (input, cache_read, output)
"""

from __future__ import annotations

import json
import pathlib
import re
import sys
from typing import Any


def analyze_run_dir(run_dir: pathlib.Path) -> dict[str, Any]:
  res: dict[str, Any] = {
      "run_dir": str(run_dir),
      "tasks": [],
      "summary": {},
  }
  results_file = run_dir / "results.json"
  if results_file.exists():
    try:
      data = json.loads(results_file.read_text(encoding="utf-8"))
      res["results_meta"] = {
          k: data.get(k)
          for k in ("submission", "model_api", "score", "completed", "total")
          if k in data
      }
    except Exception as exc:  # pylint: disable=broad-exception-caught
      res["results_error"] = str(exc)

  # Scan Harbor log for runtime_gate / EMERGENCY_SAVE / phase telemetry
  log_stats = {
      "runtime_gate_calls": 0,
      "runtime_gate_fails": 0,
      "emergency_save_triggers": 0,
      "phases": {},
      "errors": [],
  }
  for hlog in sorted(run_dir.rglob("harbor.log")):
    txt = hlog.read_text(encoding="utf-8", errors="replace")
    log_stats["runtime_gate_calls"] += txt.count("runtime_gate:")
    log_stats["runtime_gate_fails"] += txt.count("runtime_gate: ok=False")
    log_stats["emergency_save_triggers"] += txt.count("EMERGENCY_SAVE retry")
    for m in re.findall(r"phase=([A-Z0-9_]+)", txt):
      log_stats["phases"][m] = log_stats["phases"].get(m, 0) + 1
    for line in txt.splitlines():
      if any(k in line for k in ("Traceback", "Error 403", "Error 429", "BILLING_DISABLED", "FAIL")):
        if len(log_stats["errors"]) < 15:
          log_stats["errors"].append(line.strip()[:220])
  res["log_stats"] = log_stats

  # Scan trajectories if present
  rewards: list[float] = []
  for traj in sorted(run_dir.rglob("trajectory.json")):
    try:
      td = json.loads(traj.read_text(encoding="utf-8"))
    except Exception:
      continue
    steps = td.get("steps") or []
    task_name = traj.parent.name
    metrics = td.get("final_metrics") or {}
    tool_counts: dict[str, int] = {}
    for s in steps:
      tc_list = s.get("tool_calls") or []
      for tc in tc_list:
        fn = (tc.get("function_name") or tc.get("name") or "?")
        tool_counts[fn] = tool_counts.get(fn, 0) + 1
    task_entry = {
        "task": task_name,
        "steps": len(steps),
        "tools": tool_counts,
        "metrics": metrics,
    }
    res["tasks"].append(task_entry)
    if isinstance(metrics.get("reward"), (int, float)):
      rewards.append(float(metrics["reward"]))

  # Fallback: check manifest.json if analyzing an artifacts directory
  manifest = run_dir / "manifest.json"
  if manifest.exists():
    try:
      md = json.loads(manifest.read_text(encoding="utf-8"))
      m_tasks = md.get("tasks") or {}
      for name, info in sorted(m_tasks.items()):
        rw = info.get("reward")
        if isinstance(rw, (int, float)):
          rewards.append(float(rw))
        files = info.get("files") or {}
        res["tasks"].append({
            "task": name,
            "reward": rw,
            "ended": info.get("ended"),
            "file_count": len(files),
        })
    except Exception as exc:  # pylint: disable=broad-exception-caught
      res["manifest_error"] = str(exc)

  res["summary"] = {
      "task_count": len(res["tasks"]),
      "mean_reward": round(sum(rewards) / len(rewards), 4) if rewards else None,
      "nonzero_rewards": sum(1 for r in rewards if r > 0),
  }
  return res


def main() -> int:
  target = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")
  if not target.exists():
    print(f"Path not found: {target}", file=sys.stderr)
    return 1
  print(json.dumps(analyze_run_dir(target), indent=2, ensure_ascii=False))
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
