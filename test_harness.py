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
import types
import unittest
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("TASK_RELAY_URL", "http://127.0.0.1:0")
os.environ.setdefault("TASK_WORKDIR", "/")

try:
  import openai  # noqa: F401
except ModuleNotFoundError:
  _openai_stub = types.ModuleType("openai")

  class _OpenAIError(Exception):
    pass

  class _APIError(_OpenAIError):
    pass

  class _APIStatusError(_APIError):
    status_code = 0

  class _AsyncOpenAI:
    def __init__(self, **kwargs):
      self.kwargs = kwargs

  _openai_stub.OpenAIError = _OpenAIError
  _openai_stub.APIError = _APIError
  _openai_stub.APIStatusError = _APIStatusError
  _openai_stub.AsyncOpenAI = _AsyncOpenAI
  sys.modules["openai"] = _openai_stub

import runtime_gate
import serve
import task_mcp
import verify_domain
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
        "verify_domain.py",
        "verify_engineering.py",
        "taskbridge.py",
    ):
      p = HERE / name
      self.assertTrue(p.exists(), f"Missing {name}")
      py_compile.compile(str(p), doraise=True)

  def test_task_tools_matches_mcp_tools_exactly(self) -> None:
    mcp_names = {t["name"] for t in task_mcp.TOOLS}
    handler_names = set(task_mcp.HANDLERS.keys())
    serve_names = {t["function"]["name"] for t in serve.TOOLS}
    self.assertEqual(mcp_names, handler_names)
    self.assertEqual(
        serve_names,
        {
            "bash",
            "read_file",
            "write_file",
            "edit_file",
            "index_workspace",
            "verify_domain",
            "audit_deliverables",
        },
    )

  def test_agent_prompt_formats_cleanly(self) -> None:
    rendered = serve.SYSTEM.format(
        workdir="/filesystem",
        mcp="",
        minutes=45,
    )
    self.assertIn("index_workspace", rendered)
    self.assertIn("verify_domain", rendered)
    self.assertIn("audit_deliverables", rendered)
    self.assertIn("calc_model.py", rendered)
    self.assertIn("results.json", rendered)

  def test_adaptive_time_budget_phases(self) -> None:
    self.assertEqual(serve.time_phase_hint(None, None)[0], "CONTINUE")
    self.assertEqual(serve.time_phase_hint(0.30, 1400)[0], "CONTINUE")
    self.assertEqual(serve.time_phase_hint(0.60, 800)[0], "SAVE_V1")
    self.assertEqual(serve.time_phase_hint(0.80, 400)[0], "LOCK_AND_AUDIT")
    self.assertEqual(serve.time_phase_hint(0.92, 160)[0], "EMERGENCY_CLOSE")
    # Turn-based pacing overrides 6-hour (360m) clock illusion:
    self.assertEqual(
        serve.time_phase_hint(0.05, 18000, turn=14, max_turns=28)[0], "SAVE_V1"
    )
    self.assertEqual(
        serve.time_phase_hint(0.05, 18000, turn=21, max_turns=28)[0],
        "LOCK_AND_AUDIT",
    )
    self.assertEqual(
        serve.time_phase_hint(0.05, 18000, turn=25, max_turns=28)[0],
        "EMERGENCY_CLOSE",
    )
    # Earlier SAVE_V1 (35%) and LOCK_AND_AUDIT (65%) packaging reminders:
    self.assertEqual(
        serve.time_phase_hint(0.05, 18000, turn=36, max_turns=100)[0], "SAVE_V1"
    )
    self.assertEqual(
        serve.time_phase_hint(0.05, 18000, turn=66, max_turns=100)[0],
        "LOCK_AND_AUDIT",
    )

  def test_ifc_missing_building_guard_present(self) -> None:
    script = runtime_gate.build_runtime_audit_script("/tmp")
    self.assertIn("IFC_MISSING_BUILDING", script)
    self.assertIn("IFC_EXPRESS_INVALID", script)
    self.assertIn("IFC_API_BAD_KWARG", script)
    self.assertIn("IFC_DISCONNECTED_NETWORK", script)
    self.assertIn("IFC_UNREACHED_EQUIPMENT", script)
    self.assertIn("IfcBuilding", script)
    with tempfile.TemporaryDirectory() as td:
      sub = pathlib.Path(td) / "submission"
      sub.mkdir(parents=True)
      ifc = sub / "model.ifc"
      ifc.write_text(
          "ISO-10303-21;\nHEADER;\nENDSEC;\nDATA;\n#1=IFCPROJECT('id',$,'p',$,$,$,$,$,$);\nENDSEC;\nEND-ISO-10303-21;\n",
          encoding="utf-8",
      )
      proc = _run_embedded_python(runtime_gate.build_runtime_audit_script(td))
      self.assertEqual(proc.returncode, 1)
      report = runtime_gate.parse_audit_output(proc.stdout)
      self.assertIsNotNone(report)
      self.assertFalse(report["ok"])
      self.assertTrue(
          any("IFC_MISSING_BUILDING" in e for e in report["errors"]),
          report["errors"],
      )

  def test_ifc_api_bad_kwarg_detected(self) -> None:
    with tempfile.TemporaryDirectory() as td:
      out = pathlib.Path(td) / "output"
      out.mkdir(parents=True)
      bad_py = out / "solution.py"
      bad_py.write_text(
          'import ifcopenshell.api\n'
          's = ifcopenshell.api.run("system.add_system", model, ifc_class="IfcDistributionSystem", name="Tray")\n',
          encoding="utf-8",
      )
      proc = _run_embedded_python(runtime_gate.build_runtime_audit_script(td))
      self.assertEqual(proc.returncode, 1)
      report = runtime_gate.parse_audit_output(proc.stdout)
      self.assertIsNotNone(report)
      self.assertTrue(
          any("IFC_API_BAD_KWARG" in e for e in report["errors"]),
          report["errors"],
      )
      bad_py.write_text(
          'import ifcopenshell.api\n'
          's = ifcopenshell.api.run("system.add_system", model, ifc_class="IfcDistributionSystem")\n'
          's.Name = "Tray"\n',
          encoding="utf-8",
      )
      proc2 = _run_embedded_python(runtime_gate.build_runtime_audit_script(td))
      self.assertEqual(proc2.returncode, 0, proc2.stdout + proc2.stderr)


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

  def test_keep_placeholder_ignored(self) -> None:
    with tempfile.TemporaryDirectory() as td:
      out = pathlib.Path(td) / "task_keep" / "output"
      out.mkdir(parents=True)
      (out / ".keep").write_bytes(b"")
      proc = _run_embedded_python(runtime_gate.build_runtime_audit_script(td))
      self.assertEqual(proc.returncode, 1)
      report = runtime_gate.parse_audit_output(proc.stdout)
      self.assertFalse(report["ok"])
      self.assertTrue(any("NO_OUTPUT_DELIVERABLES" in e for e in report["errors"]))
      self.assertFalse(any("EMPTY_FILE" in e for e in report["errors"]))

      zp = out / "submission.zip"
      with zipfile.ZipFile(zp, "w") as z:
        z.writestr("design_record.json", json.dumps({"ok": True}))
      proc2 = _run_embedded_python(runtime_gate.build_runtime_audit_script(td))
      self.assertEqual(proc2.returncode, 0, proc2.stdout + proc2.stderr)
      report2 = runtime_gate.parse_audit_output(proc2.stdout)
      self.assertTrue(report2["ok"])
      self.assertEqual(report2["errors"], [])

  def test_unreplaced_stub_detected(self) -> None:
    with tempfile.TemporaryDirectory() as td:
      out = pathlib.Path(td) / "task_stub" / "output"
      out.mkdir(parents=True)
      sol = out / "solution.py"
      sol.write_text(
          '"""Submission stub — replace this whole file."""\n'
          'raise SystemExit("dc_model submission stub was never replaced")\n',
          encoding="utf-8",
      )
      proc = _run_embedded_python(runtime_gate.build_runtime_audit_script(td))
      self.assertEqual(proc.returncode, 1)
      report = runtime_gate.parse_audit_output(proc.stdout)
      self.assertFalse(report["ok"])
      self.assertTrue(any("UNREPLACED_STUB" in e for e in report["errors"]))

      sol.write_text('print("real model generated")\n', encoding="utf-8")
      proc2 = _run_embedded_python(runtime_gate.build_runtime_audit_script(td))
      self.assertEqual(proc2.returncode, 0, proc2.stdout + proc2.stderr)
      report2 = runtime_gate.parse_audit_output(proc2.stdout)
      self.assertTrue(report2["ok"])

  def test_png_read_file_hint(self) -> None:
    import asyncio
    png_bytes = (
        b"\x89PNG\r\n\x1a\n"
        + (13).to_bytes(4, "big")
        + b"IHDR"
        + (1200).to_bytes(4, "big")
        + (800).to_bytes(4, "big")
    )

    class _FakeSession:
      workdir = "/app/files"

      async def read_file(self, path: str) -> bytes:
        return png_bytes

    agent = serve.Agent(_FakeSession())
    msg = asyncio.run(agent.read_file("plan.png"))
    self.assertIn("1200x800 PNG image", msg)
    self.assertIn("PIL.Image", msg)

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

  def test_xlsx_pdf_dxf_png_and_template_diff(self) -> None:
    with tempfile.TemporaryDirectory() as td:
      root = pathlib.Path(td)
      # Reference template outside output/
      (root / "project").mkdir(parents=True)
      (root / "project" / "design_record.json").write_text(
          json.dumps({"project_id": "", "governing_shear": 0, "units": ""}),
          encoding="utf-8",
      )
      out = root / "task_x" / "output"
      out.mkdir(parents=True)
      # 1. Missing template key
      (out / "design_record.json").write_text(
          json.dumps({"project_id": "T1", "units": "SI"}), encoding="utf-8"
      )
      # 2. XLSX with #REF! formula error
      xlsx_bad = out / "calc.xlsx"
      with zipfile.ZipFile(xlsx_bad, "w") as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("xl/workbook.xml", "<workbook/>")
        z.writestr("xl/worksheets/sheet1.xml", "<c><v>#REF!</v></c>")
      # 3. Truncated PDF (missing %%EOF)
      (out / "memo.pdf").write_bytes(b"%PDF-1.7\n1 0 obj\n<<>>\nendobj\n")
      # 4. Unbalanced DXF
      (out / "plan.dxf").write_text("0\nSECTION\n2\nHEADER\n", encoding="utf-8")
      # 5. Tiny 8x8 PNG header
      tiny_png = b"\x89PNG\r\n\x1a\n" + (13).to_bytes(4, "big") + b"IHDR" + (8).to_bytes(4, "big") + (8).to_bytes(4, "big")
      (out / "thumb.png").write_bytes(tiny_png)

      proc = _run_embedded_python(runtime_gate.build_runtime_audit_script(td))
      self.assertEqual(proc.returncode, 1)
      report = runtime_gate.parse_audit_output(proc.stdout)
      errs = "\n".join(report["errors"])
      warns = "\n".join(report["warnings"])
      self.assertIn("MISSING_TEMPLATE_KEYS", errs)
      self.assertIn("XLSX_FORMULA_ERRORS", errs)
      self.assertIn("PDF_TRUNCATED", errs)
      self.assertIn("DXF_UNBALANCED_SECTIONS", errs)
      self.assertIn("DXF_MISSING_EOF", errs)
      self.assertIn("PNG_TINY_DIMENSIONS", warns)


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


class TestVerifyDomain(unittest.TestCase):
  def test_unit_conversion_exact(self) -> None:
    val, unit, _ = verify_domain.convert_unit(10.0, "kips")
    self.assertEqual(unit, "kN")
    self.assertAlmostEqual(val, 44.482216, places=4)

  def test_asce7_governing_combo(self) -> None:
    res = verify_domain.asce7_lrfd_combos(dead=100, live=80, wind=120, seismic=50)
    self.assertEqual(res["governing"], "LC4_1.2D+1.0W+L+0.5(Lr/S/R)")
    self.assertAlmostEqual(res["governing_value"], 320.0, places=3)

  def test_aabb_clash_and_clearance(self) -> None:
    boxes = [
        {"id": "pipe_a", "min": [0, 0, 0], "max": [100, 100, 100]},
        {"id": "beam_b", "min": [90, 0, 0], "max": [200, 100, 100]},
        {"id": "rack_c", "min": [300, 0, 0], "max": [400, 100, 100]},
    ]
    res = verify_domain.check_aabb_clearances(boxes, min_clearance=150)
    self.assertFalse(res["ok"])
    self.assertEqual(res["clash_count"], 1)
    self.assertEqual(res["clearance_violation_count"], 1)

  def test_graph_connectivity_and_dcr(self) -> None:
    g_ok = verify_domain.check_graph_connectivity(
        ["A", "B", "C"], [("A", "B"), ("B", "C")], source="A", required_nodes=["C"]
    )
    self.assertTrue(g_ok["ok"])
    g_bad = verify_domain.check_graph_connectivity(
        ["A", "B", "C"], [("A", "B")], source="A", required_nodes=["C"]
    )
    self.assertFalse(g_bad["ok"])
    self.assertEqual(g_bad["missing_required"], ["C"])

    dcr_bad = verify_domain.check_dcr_items([
        {"id": "B1", "demand": 90, "capacity": 100},
        {"id": "C1", "demand": 115, "capacity": 100},
    ])
    self.assertFalse(dcr_bad["ok"])
    self.assertEqual(dcr_bad["failures"][0]["id"], "C1")

  def test_embedded_domain_command_runs(self) -> None:
    cmd = verify_domain.build_domain_check_command({
        "boxes": [
            {"id": "p1", "min": [0, 0, 0], "max": [50, 50, 50]},
            {"id": "p2", "min": [200, 0, 0], "max": [250, 50, 50]},
        ],
        "min_clearance": 100,
        "dcr_items": [{"id": "B1", "demand": 80, "capacity": 100}],
        "graph": {"nodes": ["S", "L1"], "edges": [["S", "L1"]], "source": "S"},
        "asce7": {"dead": 50, "live": 40},
    })
    # Extract python code inside heredoc for cross-platform local test.
    body = cmd.split("<<'PY'\n", 1)[1].rsplit("\nPY", 1)[0]
    proc = _run_embedded_python(body)
    self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
    data = json.loads(proc.stdout)
    self.assertTrue(data["ok"])
    self.assertEqual(data["asce7"]["governing"], "LC2")

  def test_opt_ratchet_and_dual_check(self) -> None:
    # Minimize cost: feasible cheaper candidate accepted
    r_ok = verify_domain.evaluate_opt_ratchet(
        {"feasible": True, "objective": 100.0},
        {"feasible": True, "objective": 82.0},
        direction="minimize",
    )
    self.assertTrue(r_ok["accept"])
    self.assertAlmostEqual(r_ok["improvement_pct"], 18.0, places=3)
    # Infeasible cheaper candidate MUST be rejected (G=0)
    r_infeas = verify_domain.evaluate_opt_ratchet(
        {"feasible": True, "objective": 100.0},
        {"feasible": False, "objective": 50.0},
        direction="minimize",
    )
    self.assertFalse(r_infeas["accept"])
    # Worse feasible candidate MUST be rejected (monotonic ratchet)
    r_worse = verify_domain.evaluate_opt_ratchet(
        {"feasible": True, "objective": 100.0},
        {"feasible": True, "objective": 110.0},
        direction="minimize",
    )
    self.assertFalse(r_worse["accept"])
    # First feasible beats infeasible baseline
    r_first = verify_domain.evaluate_opt_ratchet(
        {"feasible": False, "objective": 10.0},
        {"feasible": True, "objective": 90.0},
        direction="minimize",
    )
    self.assertTrue(r_first["accept"])
    # Dual-check catches >1% divergence
    dc_ok = verify_domain.dual_check_values(
        [{"name": "shear", "primary": 100.0, "secondary": 100.5}], rel_tol=0.01
    )
    self.assertTrue(dc_ok["ok"])
    dc_bad = verify_domain.dual_check_values(
        [{"name": "moment", "primary": 100.0, "secondary": 105.0}], rel_tol=0.01
    )
    self.assertFalse(dc_bad["ok"])
    self.assertEqual(dc_bad["mismatches"][0]["name"], "moment")
    # Embedded command test for ratchet + dual_check
    cmd = verify_domain.build_domain_check_command({
        "ratchet": {
            "baseline": {"feasible": True, "objective": 120.0},
            "candidate": {"feasible": True, "objective": 95.0},
            "direction": "minimize",
        },
        "dual_check": {
            "rel_tol": 0.01,
            "pairs": [{"name": "load", "primary": 50.0, "secondary": 50.2}],
        },
    })
    body = cmd.split("<<'PY'\n", 1)[1].rsplit("\nPY", 1)[0]
    proc = _run_embedded_python(body)
    self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
    data = json.loads(proc.stdout)
    self.assertTrue(data["ok"])
    self.assertTrue(data["ratchet"]["accept"])
    self.assertTrue(data["dual_check"]["ok"])


if __name__ == "__main__":
  unittest.main(verbosity=2)
