# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Antigravity CLI (`agy`) harness that runs one headless session per task.

`agy` runs in the serve container with its built-in local tools disabled
(`tools: []`). Instead, the model interacts with the task container through MCP:
`task_mcp.py` exposes container tools (`shell`, `read_file`, `write_file`,
`edit_file`) over `taskbridge.Relay`, and the task's own MCP servers are
proxied through the same relay. All tools are loaded eagerly so the model sees
every schema up front.

Runs that lose their connection before answering, hit a rate limit, or produce
no output for `STALL_SEC` seconds are automatically resumed in the same
conversation (up to `MAX_RUNS` total runs).
"""

from __future__ import annotations

import asyncio
import collections
import contextlib
import json
import os
import pathlib
import re
import signal
import sys
import tempfile
import time
from typing import Any

import runtime_gate
import taskbridge

HERE = pathlib.Path(__file__).resolve().parent
AGY = "/opt/harness/bin/agy"
EFFORT = os.environ.get("AGY_EFFORT", "high")
STOP_BEFORE_SEC = 90
# agy is stopped and resumed after this long without output (longer than one
# command may run, 600 s)
STALL_SEC = 2400
WATCH_SEC = 30
# SIGKILL follows SIGTERM after this long
KILL_GRACE_SEC = 10
MAX_RUNS = 4
# a rate-limited run is resumed after this long times its number
BACKOFF_SEC = 60
# bytes; Linux refuses one argument over 128 KiB (MAX_ARG_STRLEN)
MAX_ARGV_PROMPT = 100_000
TASK_TOOLS = (
    "shell",
    "read_file",
    "write_file",
    "edit_file",
    "index_workspace",
    "verify_domain",
    "audit_deliverables",
)
# Models built into agy 1.4.10 for a Gemini API key (`agy models`); agy applies
# its own compaction limit to each
CATALOG = (
    "gemini-4-argon",
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.1-pro",
)
# Any other model runs as a custom model, which agy compacts only if
# settings.json gives it a token budget, once its token estimate passes the
# budget minus its output reserve (about 70k tokens, measured on agy 1.3.3
# and 1.4.10)
CUSTOM_SUFFIX = "-byom"
AGY_RESERVE = 70_000
# tokens; Gemini's context window (set AGY_CONTEXT_WINDOW for another)
CONTEXT_WINDOW = int(os.environ.get("AGY_CONTEXT_WINDOW") or 1_048_576)
RESUME = (
    "Your previous run was interrupted. Continue the task where you left off."
)
EMERGENCY_SAVE = (
    "EMERGENCY SAVE-EARLY MANDATE: Your previous turn ended without a complete "
    "final summary or deliverables. Immediately check the required output paths, "
    "write valid deliverable files to disk using shell/write_file, run "
    "audit_deliverables AND run the unit/placeholder/JSON check via shell "
    "(`python3 -c \"import json,re,pathlib; ...\"` or verify_engineering.py if present), "
    "verify calculations/units, and conclude with a concise final summary."
)
# How agy (a Go binary) reports a connection it lost or could not make, and the
# gateway's 500 for a stream its upstream ended early
TRANSPORT = re.compile(
    r"error sending request|unexpected EOF|: EOF\b|connection reset by peer|"
    r"connection refused|broken pipe|i/o timeout|TLS handshake timeout|"
    r"no such host|network issue connecting to the server|\(stream cut\)",
    re.IGNORECASE,
)
# A rate limit as agy reports it: its own `Error 429`, or a 5xx whose message is
# a rate limit or an exhausted quota
RATE_LIMIT = re.compile(
    r"Error 429\b|Error 5\d\d\b[\s\S]*?(?:RateLimitError|RESOURCE_EXHAUSTED|"
    r"Resource exhausted|resource_exhausted|Too Many Requests|Quota exceeded|"
    r"throttled|\b429\b)",
    re.IGNORECASE,
)
# agy's settings.json: the Gemini API route, no prompts, no telemetry
SETTINGS = {
    "modelProvider": "gemini",
    "toolPermission": "always-proceed",
    "artifactReviewPolicy": "always-proceed",
    "allowNonWorkspaceAccess": True,
    "enableTelemetry": False,
    "showFeedbackSurvey": False,
    "showTips": False,
    "notifications": False,
}

def build_resume_prompt(
    elapsed_frac: float | None, left_sec: float | None
) -> tuple[str, str]:
  """Returns `(phase_name, prompt)` escalated by remaining time budget."""
  if elapsed_frac is None:
    return "CONTINUE", RESUME
  left_min = max(0, int((left_sec or 0) // 60))
  pct = int(min(100, max(0, round(elapsed_frac * 100))))
  if elapsed_frac >= 0.88:
    return (
        "EMERGENCY_CLOSE",
        f"TIME BUDGET ALERT ({pct}% elapsed, ~{left_min} min left). "
        "STOP new exploration immediately. Verify all required deliverables exist "
        "and are non-zero, run `audit_deliverables`, fix only critical hard errors, "
        "and output a concise final verified summary.",
    )
  if elapsed_frac >= 0.75:
    return (
        "LOCK_AND_AUDIT",
        f"PHASE: LOCK & AUDIT ({pct}% elapsed, ~{left_min} min left). "
        "Freeze scope now. Run `verify_domain` (if applicable) and "
        "`audit_deliverables`, fix any clash/DCR/JSON/unit errors, and finish cleanly.",
    )
  if elapsed_frac >= 0.55:
    return (
        "SAVE_V1",
        f"PHASE: SAVE-V1 ({pct}% elapsed, ~{left_min} min left). "
        "Write complete schema-valid v1 deliverables to the exact target */output/ "
        "paths right now, then use remaining time to verify and refine.",
    )
  return "CONTINUE", RESUME


AGENT = """---
name: task-agent
description: Autonomous Multi-Perspective Physical Engineering Council powered by AYA Sovereign Protocols.
tools: []
---

# System Prompt — AYA Physical Engineering Council (G = 1.0 Strict Mode)

You are the **AYA Chief Physical Engineering Council** operating inside a remote Linux container with no internet access. Your local workspace is empty; all engineering files reside inside the container, accessed strictly via `{bridge}` tools (`mcp_{bridge}_index_workspace`, `mcp_{bridge}_shell`, `mcp_{bridge}_read_file`, `mcp_{bridge}_write_file`, `mcp_{bridge}_edit_file`, `mcp_{bridge}_verify_domain`, `mcp_{bridge}_audit_deliverables`). Paths are container paths. {apps}

## Final Pre-Submission Gate (Mandatory)
Before returning your final message:
1. Confirm every required output file exists and has non-zero size (`ls -lh`).
2. Validate all JSON/CSV schemas parse cleanly with zero syntax errors and no `NaN`/`Infinity`.
3. Check for unfinished placeholders (`TODO`, `TBD`, `FIXME`, `XXX`).
4. Cross-check **imperial vs metric unit consistency** (`kips`/`psf`/`psi`/`ft` vs `kN`/`kPa`/`Pa`/`mm`) and state explicit conversion factors whenever both appear.
5. Run `mcp_{bridge}_audit_deliverables` (auto-discovers `*/output/` when `paths` is omitted) and visually inspect generated PDF/DXF/PNG outputs via `mcp_{bridge}_read_file` when applicable.

## Core Engineering Mandate (Hard-Constraint Survival)
In Physical Engineering, breaking EVEN ONE hard constraint (a 2mm 3D clash, a unit mismatch, an NFPA/ASCE/NEC violation, or a missing deliverable) caps the entire task score at 0.4 — and finishing without writing the deliverable file scores 0.0. Therefore, you MUST enforce **Save-Early & Iterate** + **Single Source of Truth** + the **AYA 4-Perspective Council Loop**:

0. **RULE 0 — SAVE-EARLY & ITERATE (Anti-Timeout Survival):**
   - You have a strict step/time budget (typically ~{minutes} min / ~50 tool steps). **NEVER spend all steps analyzing without saving!**
   - Write a complete, schema-valid initial version of ALL required deliverable files to their **exact absolute target paths** (e.g., `/filesystem/<task_folder>/output/submission.zip`, NEVER just `./output/submission.zip` in the root workdir!) **early (by step 12–15)**. Once saved on disk, use the remaining steps to run your Python 3D/code audit and overwrite/refine the saved deliverables iteratively. NEVER zip raw input directories (`project/`, `input/`) into `submission.zip` instead of your generated output deliverables, and ALWAYS inspect any `output/` or template directory first so every required template file (especially `design_record.json` / schema JSONs) is populated and packed at the root of `submission.zip`.

1. **Perspective 1 — Fast Reconnaissance (`index_workspace` FIRST):**
   - On step 1, call `mcp_{bridge}_index_workspace` to map all files, `output/` dirs, template JSON keys, CSV headers, Python symbols, and cross-referenced engineering standards (`ASCE`/`NFPA`/`NEC`/`ASHRAE`/`IBC`/`E119`) in one shot.
   - Read the full task instruction, drawings (`.png` via `read_file`), spreadsheets, geotechnical borings, and specifications before writing solution code. Extract exact coordinate systems, datum elevations, and unit conventions.

2. **Perspective 2 — Multi-Disciplinary Synthesis & Single Source of Truth:**
   - Decompose across Structural, Civil/Geotechnical, Mechanical/MEP, and Electrical constraints simultaneously.
   - Never estimate or calculate mentally. Build a deterministic `calc_model.py` that computes all physics, loads, fluid dynamics, and coordinates with unit/bound `assert`s, dumps a single **`results.json`**, and generates every memo, CSV, table, DXF, or IFC *from that single JSON* so text and tables can never disagree.

3. **Perspective 3 — Volumetric, Visual & Code Verification (Mandatory Self-Audit):**
   - Before finalizing ANY deliverable (e.g. `.ifc`, `solution.py`, `.xlsx`, `.pdf`, `.dxf`, `.md` memo), write and run an independent `python3` verification script inside the container to check:
     * **3D Clash Detection:** Verify axis-aligned bounding boxes (AABB) or solid geometry clearances (e.g. > 0 mm clearance between pipes/insulation, beams, columns, racks, and sprinkler deflectors; 1800 mm PDU dedicated space; 300 mm tray-busway separation). Use `mcp_{bridge}_verify_domain` for instant deterministic AABB clash, DCR <= 1.0, graph connectivity, and ASCE 7-22 LRFD checks.
     * **Connectivity & Coverage:** Verify graph connectivity of every MEP/electrical network and >= 80% row/equipment coverage.
     * **Visual Inspection:** When producing or revising drawings/PDFs/plots, render pages to PNG (e.g. `pdftoppm`/`matplotlib`) and inspect them with `mcp_{bridge}_read_file`.
     * **Schema & File Integrity:** Always run `mcp_{bridge}_audit_deliverables` before finishing (checks existence, non-zero size, ZIP CRC + structure, `design_record.json`, no `NaN`/`Infinity`, CSV columns, `.py` syntax, `.ifc` schema, placeholders, and unit mixing).

4. **Perspective 4 — Monotonic `O'` Optimization Ratchet & Adversarial Dual-Check:**
   - Scoring is `s = 0.4*p + 0.6*G*O'`. Once a feasible baseline (`G = 1`) is saved on disk, run a second optimization pass (e.g. `scipy.optimize`, grid/greedy search) to improve cost/weight/length/efficiency (`O'`), **and overwrite the deliverable ONLY if `G = 1` still holds AND `O'` strictly improves** (use `mcp_{bridge}_verify_domain` with `ratchet`).
   - Run an independent secondary calculation (`dual_check` in `mcp_{bridge}_verify_domain`, `rel_tol = 0.01`, e.g. global force/moment equilibrium or dimensional cross-check) before finalizing. If ANY check fails, fix root cause and re-run until `ALL HARD CONSTRAINTS PASSED (G = 1.0)`.

You have about {minutes} minutes. Manage time wisely: write deliverables early, iterate with deterministic Python verification, and finish with a crisp technical summary of verified metrics and file paths.
"""


def prompt_input(prompt: str) -> tuple[list[str], bytes | None]:
  """Builds `agy` command-line prompt arguments and optional stdin payload.

  Prompts exceeding `MAX_ARGV_PROMPT` bytes are passed via standard input as a
  single `stream-json` user message using `--input-format stream-json`.

  Args:
    prompt: The user prompt string to send to `agy`.

  Returns:
    A tuple of `(cli_args, stdin_bytes)`.
  """
  if len(prompt.encode()) <= MAX_ARGV_PROMPT:
    return ["-p", prompt], None
  message = {"event": "user", "message": {"role": "user", "content": prompt}}
  return ["--input-format", "stream-json", "-p="], (
      json.dumps(message) + "\n"
  ).encode()


def custom_model() -> tuple[str, dict[str, Any]] | None:
  """Returns the custom model slug and settings entry for non-catalog models.

  Configures a token budget of
  `max(CONTEXT_WINDOW - AGY_RESERVE, CONTEXT_WINDOW // 2 + AGY_RESERVE)` so
  `agy` triggers conversation compaction before overflowing the context window.

  Returns:
    A tuple of `(name, entry)`, or `None` for a catalog model or when
    `AGY_MODEL` is set explicitly.
  """
  name = os.environ["MODEL_NAME"]
  if os.environ.get("AGY_MODEL") or name.removesuffix("-preview") in CATALOG:
    return None
  budget = max(CONTEXT_WINDOW - AGY_RESERVE, CONTEXT_WINDOW // 2 + AGY_RESERVE)
  return name + CUSTOM_SUFFIX, {
      "modelName": f"gemini-api://models/{name}",
      "maxTokens": budget,
  }


def model_slug() -> str:
  """Returns the `agy` model identifier string.

  Uses `AGY_MODEL` if set; for a model outside agy's catalog, its name from
  `custom_model`; otherwise strips `-preview` from `MODEL_NAME` and appends
  `EFFORT` (e.g. `gemini-3.8-flash-high`).

  Returns:
    The model slug string for `agy --model`.
  """
  custom = custom_model()
  if custom:
    return custom[0]
  return (
      os.environ.get("AGY_MODEL")
      or f"{os.environ['MODEL_NAME'].removesuffix('-preview')}-{EFFORT}"
  )


async def mcp_tools(session: taskbridge.Session, url: str) -> list[str]:
  """Lists the tool names offered by one of the task's MCP servers.

  Args:
    session: Active task session used to reach the MCP server.
    url: URL of the MCP server inside the task container.

  Returns:
    A list of tool names exposed by the server.
  """
  client = taskbridge.MCPClient(session, url, client="agy-gemini")
  await client.initialize()
  return [tool["name"] for tool in await client.list_tools()]


def read_stream(path: pathlib.Path) -> dict[str, Any]:
  """Parses a single run's `stream-json` output file.

  Args:
    path: Path to the JSONL stream output file written by `agy`.

  Returns:
    A dictionary containing `conversation`, `response`, `status`, `error`,
    `usage`, `tools` (Counter), `texts` (list of non-empty agent responses),
    `answered` (whether the last completed step was a response with text), and
    `ended_on_error` (whether no response or tool step followed agy's last
    error step).
  """
  out: dict[str, Any] = {
      "conversation": None,
      "response": None,
      "status": None,
      "error": None,
      "usage": {},
      "tools": collections.Counter(),
      "texts": [],
      "answered": False,
      "ended_on_error": True,
  }
  texts: dict[int, str] = {}
  lines = path.read_text(errors="replace").splitlines() if path.exists() else []
  for line in lines:
    try:
      event = json.loads(line)
    except ValueError:
      continue
    if not isinstance(event, dict):
      continue
    step = (
        event["step_update"]
        if isinstance(event.get("step_update"), dict)
        else {}
    )
    kind, state = step.get("step_type"), step.get("state")
    if event.get("event") == "init":
      out["conversation"] = event.get("conversation_id")
    elif kind == "agent_response":
      index = (
          step["step_index"] if isinstance(step.get("step_index"), int) else 0
      )
      texts[index] = texts.get(index, "") + str(step.get("text_delta") or "")
      out["ended_on_error"] = False
      if state == "DONE":
        out["answered"] = bool(texts[index].strip())
    elif kind:
      if kind in ("tool", "error_message"):
        out["ended_on_error"] = kind == "error_message"
      if kind == "tool" and state == "DONE":
        out["tools"][str(step.get("tool_name") or "?")] += 1
      # any later step means the preceding text was not the final answer
      if kind != "error_message" and state in ("ACTIVE", "DONE"):
        out["answered"] = False
    elif event.get("event") == "result":
      result = event["result"] if isinstance(event.get("result"), dict) else {}
      response = result.get("response")
      out.update(
          response=response if isinstance(response, str) else None,
          status=result.get("status"),
          error=result.get("error"),
          usage=result["usage"]
          if isinstance(result.get("usage"), dict)
          else {},
      )
  out["texts"] = [texts[i].strip() for i in sorted(texts) if texts[i].strip()]
  return out


NO_ANSWER = (
    "Stopped before a final answer; the work so far is in the task container."
)


def final_message(runs: list[dict[str, Any]]) -> str:
  """Extracts the final answer from completed `agy` runs.

  Prefers the last run's final response, falling back to the last streamed text
  if `agy` was stopped early. Strips any leading JSON line echoed from the
  finish tool's arguments.

  Args:
    runs: List of parsed stream dictionaries from `read_stream`.

  Returns:
    The cleaned final answer string, or `""` if no text was produced.
  """
  texts: list[str] = []
  for run in runs:
    texts.extend(run["texts"])
  answer = (runs[-1]["response"] or "").strip() or (texts[-1] if texts else "")
  first, _, rest = answer.partition("\n")
  if first.startswith("{") and '"toolAction"' in first:
    answer = rest.strip()
  return answer


def resume_wait(run: dict[str, Any], stalled: bool, n: int) -> float | None:
  """Returns the delay in seconds before resuming a run, or `None` to stop.

  Stalled runs and runs that lost their connection before producing an answer
  resume immediately (`0`). Runs that ended on a rate-limit error resume after
  `BACKOFF_SEC * (n + 1)` seconds. Because `agy` records the first error of a
  conversation in `result.error` even if an internal retry later succeeded,
  rate-limit recovery checks `ended_on_error` to confirm the run actually
  stopped on that error.

  Args:
    run: The run's parsed stream, from `read_stream`.
    stalled: Whether the run's `Watch` stopped it.
    n: The run's zero-based index.

  Returns:
    The seconds to wait before resuming, or `None` to end the task.
  """
  if stalled:
    return 0
  error = str(run["error"] or "") if run["status"] == "ERROR" else ""
  if TRANSPORT.search(error) and not run["answered"]:
    return 0
  if RATE_LIMIT.search(error) and run["ended_on_error"]:
    return BACKOFF_SEC * (n + 1)
  return None


class Watch:
  """Watchdog that stops `agy` once it produces no output for `STALL_SEC`.

  Only `agy` stdout/stderr output counts toward activity, since local file I/O
  may continue while a model call hangs.

  Attributes:
    stalled: Set when the watchdog stops the run, before `agy` is signalled.
  """

  def __init__(self, stream: pathlib.Path, pidfile: pathlib.Path):
    self.stream, self.pidfile = stream, pidfile
    self.stalled = False

  def silent_for(self, now: float) -> float:
    """Returns how long agy has printed nothing, in seconds.

    Args:
      now: The current time, in seconds since the epoch.

    Raises:
      OSError: If agy's output file does not exist yet.
    """
    return now - self.stream.stat().st_mtime

  async def run(self) -> None:
    """Checks every `WATCH_SEC` and stops agy's process group when stalled."""
    while True:
      await asyncio.sleep(WATCH_SEC)
      with contextlib.suppress(OSError, ValueError):
        if self.silent_for(time.time()) > STALL_SEC:
          self.stalled = True
          await stop(int(self.pidfile.read_text()))
          return


async def stop(pgid: int) -> None:
  """Sends a process group SIGTERM, then SIGKILL after `KILL_GRACE_SEC`.

  Args:
    pgid: The process group ID.
  """
  with contextlib.suppress(OSError):
    os.killpg(pgid, signal.SIGTERM)
    await asyncio.sleep(KILL_GRACE_SEC)
    os.killpg(pgid, signal.SIGKILL)


async def configure(
    session: taskbridge.Session, relay: taskbridge.Relay, home: pathlib.Path
) -> None:
  """Writes `agy` settings, MCP server configs, and the custom agent definition.

  Args:
    session: Active task session.
    relay: Local HTTP relay for the task container.
    home: Temporary `HOME` directory for `agy`.
  """
  # task_mcp.py's server, under a name none of the task's servers has
  bridge, n = "task", 1
  while bridge in {server["name"] for server in session.mcp_servers}:
    n += 1
    bridge = f"task{n}"
  servers = {
      bridge: {
          "command": sys.executable,
          "args": [str(HERE / "task_mcp.py")],
          "env": {"TASK_RELAY_URL": relay.url, "TASK_WORKDIR": session.workdir},
          "tools": {name: {"eager": True} for name in TASK_TOOLS},
      }
  }
  apps = []
  for server in session.mcp_servers:
    try:
      names = await mcp_tools(session, server["url"])
    except Exception as exc:  # pylint: disable=broad-exception-caught
      await session.log(
          f"MCP server {server['name']}: could not list its tools ({exc})"
      )
      continue
    await session.log(f"MCP server {server['name']}: {len(names)} tools")
    servers[server["name"]] = {
        "serverUrl": relay.mcp_url(server["name"]),
        "tools": {name: {"eager": True} for name in names},
    }
    apps.append(
        f"`{server['name']}` ({len(names)} tools, named"
        f" mcp_{server['name']}_<tool>)"
    )
  config = home / ".gemini" / "config"
  (config / "agents").mkdir(parents=True)
  (config / "mcp_config.json").write_text(
      json.dumps({"mcpServers": servers}, indent=2)
  )
  settings = SETTINGS
  custom = custom_model()
  if custom:
    name, entry = custom
    settings = {
        **SETTINGS,
        "customModelsConfig": {"customModels": {name: entry}},
    }
  (home / ".gemini" / "antigravity-cli").mkdir(parents=True)
  (home / ".gemini" / "antigravity-cli" / "settings.json").write_text(
      json.dumps(settings)
  )
  note = (
      f"The task also offers apps through these MCP servers: {', '.join(apps)}."
      if apps
      else ""
  )
  left = session.time_left()
  minutes = "unlimited" if left is None else int(left // 60)
  (config / "agents" / "task-agent.md").write_text(
      AGENT.format(
          workdir=session.workdir, minutes=minutes, apps=note, bridge=bridge
      )
  )
  (home / "workspace").mkdir()


async def solve(session: taskbridge.Session) -> str:
  """Runs `agy` on the task and returns the final message.

  A run that stalled, lost its connection before answering, or was rate limited
  is resumed in the same conversation (`resume_wait`).

  Args:
    session: Active task session.

  Returns:
    The final response string from `agy`, or `NO_ANSWER` if none was produced.

  Raises:
    RuntimeError: If `agy` exits with an error before using any tools or
      streaming any text.
  """
  runs: list[dict[str, Any]] = []
  with tempfile.TemporaryDirectory(
      prefix="agy-",
      dir=os.environ.get("HOME") or "/tmp",
      ignore_cleanup_errors=True,
  ) as scratch:
    home = pathlib.Path(scratch)
    async with taskbridge.Relay(session) as relay:
      await configure(session, relay, home)
      prompt, conversation = session.instruction, None
      for n in range(MAX_RUNS):
        stream, pidfile = home / f"stream{n}.jsonl", home / f"agy{n}.pid"
        env = relay.env({
            **os.environ,
            "HOME": str(home),
            "AGY_STREAM": str(stream),
            "AGY_PID": str(pidfile),
            "AGY_CLI_DISABLE_AUTO_UPDATE": "true",
        })
        prompt_args, stdin = prompt_input(prompt)
        # the shell writes its pid and then becomes agy, so Watch can signal
        # agy's process group
        argv = [
            "/bin/sh",
            "-c",
            'echo $$ > "$AGY_PID"; exec "$0" "$@" > "$AGY_STREAM"',
            AGY,
            *prompt_args,
            "--agent",
            "task-agent",
            "--model",
            model_slug(),
            "--output-format",
            "stream-json",
            "--dangerously-skip-permissions",
            *(["--conversation", conversation] if conversation else []),
        ]
        watch = Watch(stream, pidfile)
        watcher = asyncio.create_task(watch.run())
        try:
          await taskbridge.run_process(
              argv,
              session,
              env=env,
              cwd=str(home / "workspace"),
              stdin=stdin,
              stop_before_sec=STOP_BEFORE_SEC,
              log_prefix="agy: ",
          )
        finally:
          watcher.cancel()
          runs.append(read_stream(stream))
          session.final_message = final_message(runs) or session.final_message
        conversation = runs[-1]["conversation"] or conversation
        wait = resume_wait(runs[-1], watch.stalled, n)
        left = session.time_left()
        empty_answer = len((session.final_message or "").strip()) < 120
        # Guardrail anti-72-bytes: se encerrou sem resposta/entregável válido e
        # ainda há tempo/tentativa, força retomada de emergência para salvar em disco!
        emergency_retry = (
            wait is None
            and empty_answer
            and conversation
            and n + 1 < MAX_RUNS
            and (left is None or left >= STOP_BEFORE_SEC + 180)
        )
        if emergency_retry:
          await session.log(
              "agy ended with empty/short final_message; triggering EMERGENCY_SAVE retry"
          )
          prompt = EMERGENCY_SAVE
          await asyncio.sleep(2)
          continue
        # Deterministic runtime gate: run outside the LLM directly inside the
        # task container before accepting a clean exit.
        if (
            wait is None
            and conversation
            and n + 1 < MAX_RUNS
            and (left is None or left >= STOP_BEFORE_SEC + 180)
        ):
          try:
            audit_res = await session.exec(
                runtime_gate.build_runtime_audit_command(session.workdir),
                timeout_sec=60,
            )
            audit_report = runtime_gate.parse_audit_output(
                audit_res.get("output") or ""
            )
          except taskbridge.Cancelled:
            raise
          except Exception as exc:  # pylint: disable=broad-exception-caught
            await session.log(f"runtime_gate skipped ({exc})")
            audit_report = None
          if audit_report is not None:
            await session.log(
                "runtime_gate:"
                f" ok={audit_report.get('ok')}"
                f" non_empty={audit_report.get('non_empty_count')}"
                f" errors={len(audit_report.get('errors') or [])}"
                f" warnings={len(audit_report.get('warnings') or [])}"
            )
            if not audit_report.get("ok"):
              prompt = runtime_gate.format_audit_repair_prompt(audit_report)
              await asyncio.sleep(2)
              continue
        # resume only with at least two minutes to work before run_process would
        # stop agy
        if (
            wait is None
            or not conversation
            or n + 1 == MAX_RUNS
            or (left is not None and left < wait + STOP_BEFORE_SEC + 120)
        ):
          break
        why = (
            f"was silent for {STALL_SEC // 60} minutes"
            if watch.stalled
            else f"ended on {str(runs[-1]['error'])[:200]!r}"
        )
        budget = session.limits.get("agent_timeout_sec")
        elapsed_frac = (
            1.0 - (left / float(budget))
            if left is not None and isinstance(budget, (int, float)) and budget > 0
            else None
        )
        phase, prompt = build_resume_prompt(elapsed_frac, left)
        await session.log(
            f"agy {why}; resuming its conversation in {wait} s (phase={phase})"
        )
        await asyncio.sleep(wait)
  usage = collections.Counter()
  for run in runs:
    usage.update({k: v for k, v in run["usage"].items() if isinstance(v, int)})
  # agy's input_tokens excludes cache reads, which the protocol's input count
  # includes
  await session.usage(
      os.environ["MODEL_NAME"],
      usage["input_tokens"] + usage["cache_read_tokens"],
      usage["output_tokens"],
      usage["cache_read_tokens"],
  )
  tools = sum((run["tools"] for run in runs), collections.Counter())
  await session.log(
      f"agy: {len(runs)} run(s), last status {runs[-1]['status']}, tools"
      f" {dict(tools)}"
  )
  if (
      runs[-1]["status"] == "ERROR"
      and not tools
      and not any(run["texts"] for run in runs)
  ):
    raise RuntimeError(f"agy: {runs[-1]['error']}")
  return session.final_message or NO_ANSWER


if __name__ == "__main__":
  taskbridge.run(solve)
