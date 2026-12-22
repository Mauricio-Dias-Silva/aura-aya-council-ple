# Copyright 2026 Mauricio Dias da Silva (AURA Sovereign Engineering)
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

"""Zero-dependency unit & integration test suite for aura-aya-council-ple."""

from __future__ import annotations

import json
import os
import pathlib
import py_compile
import subprocess
import sys
import tempfile
import unittest
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("TASK_RELAY_URL", "http://127.0.0.1:0")
os.environ.setdefault("TASK_WORKDIR", "/")

import runtime_gate
import serve
import task_mcp
import verify_engineering


def _run_embedded_python(script: str) -> subprocess.CompletedProcess[str]:
  return subprocess.run(
      [sys.executable, "-c", script],
      capture_output=True,
      text=True,
      timeout=30,
  )


class TestSchemaAndWiring(unittest.TestCase):
  def test_all_python_files_compile(self) -> None:
    for name in (
        "serve.py",
        "task_mcp.py",
        "runtime_gate.py",
        "verify_engineering.py",
        "taskbridge.py",
    ):
      p = HERE / name
      self.assertTrue(p.exists(), f"Missing {name}")
      py_compile.compile(str(p), doraise=True)

  def test_task_tools_matches_mcp_tools_exactly(self) -> None:
    mcp_names = {t["name"] for t in task_mcp.TOOLS}
    handler_names = set(task_mcp.HANDLERS.keys())
    serve_names = set(serve.TASK_TOOLS)
    self.assertEqual(mcp_names, handler_names)
    self.assertEqual(mcp_names, serve_names)
    self.assertIn("index_workspace", serve_names)
    self.assertIn("audit_deliverables", serve_names)

  def test_agent_prompt_formats_cleanly(self) -> None:
    rendered = serve.AGENT.format(
        workdir="/filesystem",
        minutes=45,
        apps="App X",
        bridge="task",
    )
    self.assertIn("mcp_task_index_workspace", rendered)
    self.assertIn("mcp_task_audit_deliverables", rendered)
    self.assertIn("calc_model.py", rendered)
    self.assertIn("results.json", rendered)


class TestRuntimeGate(unittest.TestCase):
  def test_empty_output_dir_fails(self) -> None:
    with tempfile.TemporaryDirectory() as td:
      (pathlib.Path(td) / "task_a" / "output").mkdir(parents=True)
      proc = _run_embedded_python(runtime_gate.build_runtime_audit_script(td))
      self.assertEqual(proc.returncode, 1)
      report = runtime_gate.parse_audit_output(proc.stdout)
      self.assertIsNotNone(report)
      self.assertFalse(report["ok"])
      self.assertTrue(any("NO_OUTPUT_DELIVERABLES" in e for e in report["errors"]))
      prompt = runtime_gate.format_audit_repair_prompt(report)
      self.assertIn("NO_OUTPUT_DELIVERABLES", prompt)

  def test_valid_zip_and_json_pass(self) -> None:
    with tempfile.TemporaryDirectory() as td:
      out = pathlib.Path(td) / "task_ok" / "output"
      out.mkdir(parents=True)
      zp = out / "submission.zip"
      with zipfile.ZipFile(zp, "w") as z:
        z.writestr("design_record.json", json.dumps({"load_kips": 12.5, "ok": True}))
        z.writestr("memo.md", "# Summary\nLoad = 12.5 kips (55.6 kN; 1 kip = 4.448 kN)\n")
      proc = _run_embedded_python(runtime_gate.build_runtime_audit_script(td))
      self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
      report = runtime_gate.parse_audit_output(proc.stdout)
      self.assertTrue(report["ok"])
      self.assertEqual(report["non_empty_count"], 1)
      self.assertEqual(report["errors"], [])

  def test_zip_with_raw_input_and_nan_json_fail(self) -> None:
    with tempfile.TemporaryDirectory() as td:
      out = pathlib.Path(td) / "task_bad" / "output"
      out.mkdir(parents=True)
      zp = out / "submission.zip"
      with zipfile.ZipFile(zp, "w") as z:
        z.writestr("project/raw.txt", "oops")
        z.writestr("design_record.json", '{"val": NaN}')
      (out / "broken.py").write_text("def oops(:\n", encoding="utf-8")
      (out / "notes.md").write_text("Shear = 10 kips = 44.5 kN TODO\n", encoding="utf-8")
      proc = _run_embedded_python(runtime_gate.build_runtime_audit_script(td))
      self.assertEqual(proc.returncode, 1)
      report = runtime_gate.parse_audit_output(proc.stdout)
      self.assertFalse(report["ok"])
      errs = "\n".join(report["errors"])
      warns = "\n".join(report["warnings"])
      self.assertIn("RAW_INPUT_IN_ZIP", errs)
      self.assertIn("ZIP_JSON_NONFINITE", errs)
      self.assertIn("PY_SYNTAX_ERROR", errs)
      self.assertIn("PLACEHOLDERS", warns)
      self.assertIn("MIXED_UNITS", warns)

  def test_ragged_csv_warns(self) -> None:
    with tempfile.TemporaryDirectory() as td:
      out = pathlib.Path(td) / "output"
      out.mkdir(parents=True)
      (out / "table.csv").write_text("a,b,c\n1,2,3\n4,5\n", encoding="utf-8")
      proc = _run_embedded_python(runtime_gate.build_runtime_audit_script(td))
      self.assertEqual(proc.returncode, 0)
      report = runtime_gate.parse_audit_output(proc.stdout)
      self.assertTrue(any("CSV_RAGGED_ROW" in w for w in report["warnings"]))


class TestWorkspaceIndexer(unittest.TestCase):
  def test_indexes_templates_symbols_headers_and_standards(self) -> None:
    with tempfile.TemporaryDirectory() as td:
      root = pathlib.Path(td)
      (root / "task" / "output").mkdir(parents=True)
      (root / "task" / "design_record.json").write_text(
          json.dumps({"project": "demo", "units": "SI"}), encoding="utf-8"
      )
      (root / "task" / "loads.csv").write_text(
          "member,shear_kn,moment_knm\nB1,45,120\n", encoding="utf-8"
      )
      (root / "task" / "calc_model.py").write_text(
          "class BeamCheck:\n    pass\n\ndef compute_shear(v):\n    return v\n",
          encoding="utf-8",
      )
      (root / "task" / "spec.md").write_text(
          "# Structural Basis\nPer ASCE 7-22 and NFPA 13, verify E119 rating.\n",
          encoding="utf-8",
      )
      proc = _run_embedded_python(runtime_gate.build_index_workspace_script(td))
      self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
      data = json.loads(proc.stdout)
      self.assertEqual(data["total_indexed"], 4)
      self.assertEqual(len(data["output_dirs"]), 1)
      self.assertEqual(len(data["key_templates"]), 1)
      self.assertIn("ASCE 7-22", data["standards_cross_ref"])
      self.assertIn("NFPA 13", data["standards_cross_ref"])
      self.assertIn("E119", data["standards_cross_ref"])
      by_name = {pathlib.Path(f["rel"]).name: f for f in data["files"]}
      self.assertEqual(by_name["design_record.json"]["json_keys"], ["project", "units"])
      self.assertEqual(by_name["loads.csv"]["csv_headers"], ["member", "shear_kn", "moment_knm"])
      self.assertEqual(by_name["calc_model.py"]["py_symbols"], ["BeamCheck", "compute_shear"])


class TestVerifyEngineering(unittest.TestCase):
  def test_detects_empty_and_mixed_units(self) -> None:
    with tempfile.TemporaryDirectory() as td:
      root = pathlib.Path(td)
      (root / "ok.md").write_text("Load = 10 kips (44.48 kN; 1 kip = 4.448 kN)\n", encoding="utf-8")
      res_ok = verify_engineering.audit_directory(str(root))
      self.assertTrue(res_ok["ok"])
      self.assertEqual(res_ok["warnings_count"], 0)

      (root / "empty.txt").write_text("", encoding="utf-8")
      (root / "bad.md").write_text("TODO: check 10 kips vs 50 kN\n", encoding="utf-8")
      res_bad = verify_engineering.audit_directory(str(root))
      self.assertFalse(res_bad["ok"])
      self.assertGreaterEqual(res_bad["warnings_count"], 3)


if __name__ == "__main__":
  unittest.main(verbosity=2)
