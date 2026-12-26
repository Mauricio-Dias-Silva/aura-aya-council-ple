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

"""Domain-specific physical-engineering verifiers (100% stdlib, Linux-safe).

Catches high-penalty PLE hard-constraint failures BEFORE submission:
1. 3D AABB clash & clearance violations (`check_aabb_clearances`).
2. Graph connectivity & coverage gaps for MEP/electrical routing (`check_graph_connectivity`).
3. Structural DCR (`demand / capacity > 1.0`) & equilibrium checks (`check_dcr_items`).
4. Canonical ASCE 7-22 LRFD load combinations (`asce7_lrfd_combos`).
5. Exact engineering unit conversions (`convert_unit`).
"""

from __future__ import annotations

from collections import deque
import json
from typing import Any

# Exact SI / Imperial conversion factors (NIST SP 811).
UNIT_TO_SI: dict[str, tuple[str, float]] = {
    "kip": ("kN", 4.4482216152605),
    "kips": ("kN", 4.4482216152605),
    "lb": ("N", 4.4482216152605),
    "lbs": ("N", 4.4482216152605),
    "lbf": ("N", 4.4482216152605),
    "ft": ("m", 0.3048),
    "in": ("mm", 25.4),
    "psf": ("kPa", 0.04788025898033584),
    "psi": ("kPa", 6.894757293168361),
    "ksi": ("MPa", 6.894757293168361),
    "plf": ("kN/m", 0.01459390293720636),
    "klf": ("kN/m", 14.59390293720636),
    "kip-ft": ("kN-m", 1.3558179483314004),
    "ft-kip": ("kN-m", 1.3558179483314004),
    "btu/h": ("W", 0.2930710701722222),
    "ton": ("kW", 3.5168528420667),  # refrigeration ton
    "kN": ("kN", 1.0),
    "N": ("N", 1.0),
    "m": ("m", 1.0),
    "mm": ("mm", 1.0),
    "kPa": ("kPa", 1.0),
    "MPa": ("MPa", 1.0),
    "W": ("W", 1.0),
    "kW": ("kW", 1.0),
}


def convert_unit(value: float, from_unit: str) -> tuple[float, str, float]:
  """Converts a value to its canonical SI target unit using NIST factors."""
  key = from_unit.strip()
  if key not in UNIT_TO_SI:
    key = key.lower()
  if key not in UNIT_TO_SI:
    raise ValueError(f"Unsupported unit: {from_unit!r}")
  target, factor = UNIT_TO_SI[key]
  return value * factor, target, factor


def asce7_lrfd_combos(
    dead: float = 0.0,
    live: float = 0.0,
    roof_live: float = 0.0,
    snow: float = 0.0,
    rain: float = 0.0,
    wind: float = 0.0,
    seismic: float = 0.0,
) -> dict[str, Any]:
  """Evaluates core ASCE 7-22 LRFD strength load combinations."""
  lr_s_r = max(roof_live, snow, rain)
  combos = {
      "LC1_1.4D": 1.4 * dead,
      "LC2_1.2D+1.6L+0.5(Lr/S/R)": 1.2 * dead + 1.6 * live + 0.5 * lr_s_r,
      "LC3_1.2D+1.6(Lr/S/R)+L": 1.2 * dead + 1.6 * lr_s_r + live,
      "LC4_1.2D+1.0W+L+0.5(Lr/S/R)": (
          1.2 * dead + 1.0 * wind + live + 0.5 * lr_s_r
      ),
      "LC5_1.2D+1.0E+L+0.2S": 1.2 * dead + 1.0 * seismic + live + 0.2 * snow,
      "LC6_0.9D+1.0W": 0.9 * dead + 1.0 * wind,
      "LC7_0.9D+1.0E": 0.9 * dead + 1.0 * seismic,
  }
  governing_name = max(combos, key=combos.__getitem__)
  return {
      "combos": {k: round(v, 4) for k, v in combos.items()},
      "governing": governing_name,
      "governing_value": round(combos[governing_name], 4),
  }


def _axis_gap(a_min: float, a_max: float, b_min: float, b_max: float) -> float:
  if a_max < b_min:
    return b_min - a_max
  if b_max < a_min:
    return a_min - b_max
  return -min(a_max - b_min, b_max - a_min)


def check_aabb_clearances(
    boxes: list[dict[str, Any]],
    min_clearance: float = 0.0,
    ignore_pairs: list[tuple[str, str]] | None = None,
) -> dict[str, Any]:
  """Checks pairwise 3D AABB clearances.

  Each box requires: `id`, `min`: [x, y, z], `max`: [x, y, z].
  Positive gap = separated; negative gap = volumetric overlap (clash).
  """
  ignored = {tuple(sorted(p)) for p in (ignore_pairs or [])}
  clashes: list[dict[str, Any]] = []
  clearance_violations: list[dict[str, Any]] = []
  pairs_checked = 0

  for i in range(len(boxes)):
    bi = boxes[i]
    ai_min, ai_max = bi["min"], bi["max"]
    for j in range(i + 1, len(boxes)):
      bj = boxes[j]
      key = tuple(sorted((str(bi["id"]), str(bj["id"]))))
      if key in ignored:
        continue
      pairs_checked += 1
      gx = _axis_gap(ai_min[0], ai_max[0], bj["min"][0], bj["max"][0])
      gy = _axis_gap(ai_min[1], ai_max[1], bj["min"][1], bj["max"][1])
      gz = _axis_gap(ai_min[2], ai_max[2], bj["min"][2], bj["max"][2])
      # Separated if ANY axis has positive gap; otherwise overlapped on all 3 axes.
      if gx > 0 or gy > 0 or gz > 0:
        sep = max(gx, gy, gz)
        if sep < min_clearance:
          clearance_violations.append({
              "pair": list(key),
              "clearance": round(sep, 4),
              "required": min_clearance,
          })
      else:
        penetration = min(abs(gx), abs(gy), abs(gz))
        clashes.append({
            "pair": list(key),
            "penetration": round(penetration, 4),
            "axis_gaps": [round(gx, 4), round(gy, 4), round(gz, 4)],
        })

  return {
      "ok": len(clashes) == 0 and len(clearance_violations) == 0,
      "pairs_checked": pairs_checked,
      "clash_count": len(clashes),
      "clearance_violation_count": len(clearance_violations),
      "clashes": clashes[:30],
      "clearance_violations": clearance_violations[:30],
  }


def check_graph_connectivity(
    nodes: list[str],
    edges: list[list[str] | tuple[str, str]],
    source: str | None = None,
    required_nodes: list[str] | None = None,
) -> dict[str, Any]:
  """Checks undirected network connectivity and required-node coverage."""
  adj: dict[str, set[str]] = {str(n): set() for n in nodes}
  for u, v in edges:
    su, sv = str(u), str(v)
    adj.setdefault(su, set()).add(sv)
    adj.setdefault(sv, set()).add(su)
  if not adj:
    return {"ok": False, "error": "empty graph", "reached": 0, "total": 0}
  start = str(source) if source is not None else next(iter(adj))
  if start not in adj:
    return {"ok": False, "error": f"source node {start!r} not in graph"}
  seen: set[str] = {start}
  q = deque([start])
  while q:
    cur = q.popleft()
    for nxt in adj[cur]:
      if nxt not in seen:
        seen.add(nxt)
        q.append(nxt)
  unreachable = sorted(set(adj.keys()) - seen)
  req = [str(r) for r in (required_nodes or [])]
  missing_req = sorted(set(req) - seen)
  coverage = (len(seen) / len(adj)) if adj else 0.0
  return {
      "ok": len(missing_req) == 0 and len(unreachable) == 0,
      "total_nodes": len(adj),
      "reached_nodes": len(seen),
      "coverage": round(coverage, 4),
      "unreachable": unreachable[:30],
      "missing_required": missing_req[:30],
  }


def check_dcr_items(items: list[dict[str, Any]], max_dcr: float = 1.0) -> dict[str, Any]:
  """Checks demand/capacity ratios (`demand`, `capacity`, `id`)."""
  failures: list[dict[str, Any]] = []
  results: list[dict[str, Any]] = []
  for item in items:
    cap = float(item["capacity"])
    dem = float(item["demand"])
    if cap <= 0:
      failures.append({"id": item["id"], "error": f"non-positive capacity {cap}"})
      continue
    dcr = dem / cap
    rec = {"id": item["id"], "dcr": round(dcr, 4), "ok": dcr <= max_dcr}
    results.append(rec)
    if dcr > max_dcr:
      failures.append(rec)
  max_seen = max((r["dcr"] for r in results), default=0.0)
  return {
      "ok": len(failures) == 0,
      "checked": len(items),
      "max_dcr": max_seen,
      "limit": max_dcr,
      "failures": failures[:30],
  }


def evaluate_opt_ratchet(
    baseline: dict[str, Any],
    candidate: dict[str, Any],
    direction: str = "minimize",
) -> dict[str, Any]:
  """Monotonic optimization ratchet for PLE scoring (`s = 0.4p + 0.6*G*O'`).

  Accepts `candidate` ONLY when `candidate.feasible` is True (`G = 1`) AND
  its objective strictly improves over a feasible `baseline`. If `baseline`
  is infeasible (`G = 0`), any feasible candidate is accepted immediately.
  """
  if direction not in ("minimize", "maximize"):
    raise ValueError(f"direction must be 'minimize' or 'maximize', got {direction!r}")
  b_feas = bool(baseline.get("feasible", False))
  c_feas = bool(candidate.get("feasible", False))
  b_obj = float(baseline["objective"])
  c_obj = float(candidate["objective"])
  if not c_feas:
    return {
        "accept": False,
        "reason": "REJECT_INFEASIBLE (G=0): keep baseline.",
        "direction": direction,
        "baseline_objective": b_obj,
        "candidate_objective": c_obj,
        "delta": round(c_obj - b_obj, 6),
    }
  if not b_feas:
    return {
        "accept": True,
        "reason": "ACCEPT_FIRST_FEASIBLE (G=0->1).",
        "direction": direction,
        "baseline_objective": b_obj,
        "candidate_objective": c_obj,
        "delta": round(c_obj - b_obj, 6),
    }
  improved = (c_obj < b_obj) if direction == "minimize" else (c_obj > b_obj)
  pct = ((b_obj - c_obj) / abs(b_obj) * 100.0) if (direction == "minimize" and b_obj != 0) else (
      ((c_obj - b_obj) / abs(b_obj) * 100.0) if b_obj != 0 else 0.0
  )
  return {
      "accept": improved,
      "reason": (
          f"ACCEPT_IMPROVED ({pct:.2f}% better, G=1)."
          if improved
          else f"REJECT_NO_IMPROVEMENT ({pct:.2f}%, keep baseline)."
      ),
      "direction": direction,
      "baseline_objective": b_obj,
      "candidate_objective": c_obj,
      "delta": round(c_obj - b_obj, 6),
      "improvement_pct": round(pct, 4),
  }


def dual_check_values(
    pairs: list[dict[str, Any]], rel_tol: float = 0.01
) -> dict[str, Any]:
  """Adversarial dual-check comparing primary vs independent secondary math.

  Each entry requires: `name`, `primary`, `secondary`.
  """
  mismatches: list[dict[str, Any]] = []
  for row in pairs:
    name = str(row["name"])
    a = float(row["primary"])
    b = float(row["secondary"])
    denom = max(abs(a), abs(b), 1e-12)
    rel_err = abs(a - b) / denom
    if rel_err > rel_tol:
      mismatches.append({
          "name": name,
          "primary": a,
          "secondary": b,
          "rel_err": round(rel_err, 6),
          "tol": rel_tol,
      })
  return {
      "ok": len(mismatches) == 0,
      "checked": len(pairs),
      "rel_tol": rel_tol,
      "mismatches": mismatches[:30],
  }


def build_domain_check_command(spec: dict[str, Any]) -> str:
  """Builds a bash command to run `verify_domain` checks inside the container."""
  payload = json.dumps(spec)
  code = f"""
import json, sys
from collections import deque
spec = json.loads({json.dumps(payload)})
out = {{"ok": True}}
def _gap(a0, a1, b0, b1):
    if a1 < b0: return b0 - a1
    if b1 < a0: return a0 - b1
    return -min(a1 - b0, b1 - a0)
if "boxes" in spec:
    boxes = spec["boxes"]; mc = float(spec.get("min_clearance", 0.0))
    clashes, vi = [], []
    for i in range(len(boxes)):
        for j in range(i+1, len(boxes)):
            bi, bj = boxes[i], boxes[j]
            gx = _gap(bi["min"][0], bi["max"][0], bj["min"][0], bj["max"][0])
            gy = _gap(bi["min"][1], bi["max"][1], bj["min"][1], bj["max"][1])
            gz = _gap(bi["min"][2], bi["max"][2], bj["min"][2], bj["max"][2])
            if gx > 0 or gy > 0 or gz > 0:
                sep = max(gx, gy, gz)
                if sep < mc: vi.append({{"pair": [bi["id"], bj["id"]], "clearance": round(sep, 4)}})
            else:
                clashes.append({{"pair": [bi["id"], bj["id"]], "penetration": round(min(abs(gx), abs(gy), abs(gz)), 4)}})
    out["aabb"] = {{"ok": not clashes and not vi, "clashes": clashes[:20], "clearance_violations": vi[:20]}}
    if clashes or vi: out["ok"] = False
if "dcr_items" in spec:
    lim = float(spec.get("max_dcr", 1.0)); fails = []
    for it in spec["dcr_items"]:
        c = float(it["capacity"]); d = float(it["demand"])
        if c <= 0 or (d / c) > lim: fails.append({{"id": it["id"], "dcr": round(d / c, 4) if c > 0 else None}})
    out["dcr"] = {{"ok": not fails, "failures": fails[:20]}}
    if fails: out["ok"] = False
if "graph" in spec:
    g = spec["graph"]; adj = {{str(n): set() for n in g.get("nodes", [])}}
    for u, v in g.get("edges", []):
        adj.setdefault(str(u), set()).add(str(v)); adj.setdefault(str(v), set()).add(str(u))
    src = str(g.get("source")) if g.get("source") is not None else (next(iter(adj)) if adj else "")
    seen = set([src]) if src in adj else set(); q = deque(seen)
    while q:
        cur = q.popleft()
        for nx in adj[cur]:
            if nx not in seen: seen.add(nx); q.append(nx)
    miss = sorted(set(str(x) for x in g.get("required_nodes", [])) - seen)
    unr = sorted(set(adj.keys()) - seen)
    out["graph"] = {{"ok": not miss and not unr, "coverage": round(len(seen)/len(adj), 4) if adj else 0.0, "unreachable": unr[:20], "missing_required": miss[:20]}}
    if miss or unr: out["ok"] = False
if "asce7" in spec:
    a = spec["asce7"]
    D, L = float(a.get("dead", 0)), float(a.get("live", 0))
    Lr, S, R = float(a.get("roof_live", 0)), float(a.get("snow", 0)), float(a.get("rain", 0))
    W, E = float(a.get("wind", 0)), float(a.get("seismic", 0))
    m = max(Lr, S, R)
    combos = {{"LC1": 1.4*D, "LC2": 1.2*D+1.6*L+0.5*m, "LC3": 1.2*D+1.6*m+L, "LC4": 1.2*D+W+L+0.5*m, "LC5": 1.2*D+E+L+0.2*S, "LC6": 0.9*D+W, "LC7": 0.9*D+E}}
    gov = max(combos, key=combos.__getitem__)
    out["asce7"] = {{"combos": {{k: round(v, 4) for k, v in combos.items()}}, "governing": gov, "governing_value": round(combos[gov], 4)}}
if "ratchet" in spec:
    rt = spec["ratchet"]
    b = rt["baseline"]; c = rt["candidate"]; direction = rt.get("direction", "minimize")
    bf = bool(b.get("feasible", False)); cf = bool(c.get("feasible", False))
    bo = float(b["objective"]); co = float(c["objective"])
    if not cf:
        acc, reason = False, "REJECT_INFEASIBLE (G=0)"
    elif not bf:
        acc, reason = True, "ACCEPT_FIRST_FEASIBLE (G=0->1)"
    else:
        acc = (co < bo) if direction == "minimize" else (co > bo)
        reason = "ACCEPT_IMPROVED" if acc else "REJECT_NO_IMPROVEMENT"
    out["ratchet"] = {{"accept": acc, "reason": reason, "direction": direction, "baseline": bo, "candidate": co, "delta": round(co - bo, 6)}}
if "dual_check" in spec:
    dc = spec["dual_check"]; tol = float(dc.get("rel_tol", 0.01)); mm = []
    for row in dc.get("pairs", []):
        a = float(row["primary"]); b = float(row["secondary"])
        re_ = abs(a - b) / max(abs(a), abs(b), 1e-12)
        if re_ > tol: mm.append({{"name": str(row["name"]), "primary": a, "secondary": b, "rel_err": round(re_, 6)}})
    out["dual_check"] = {{"ok": not mm, "rel_tol": tol, "mismatches": mm[:20]}}
    if mm: out["ok"] = False
print(json.dumps(out, ensure_ascii=False))
sys.exit(0 if out["ok"] else 1)
"""
  return f"python3 - <<'PY'\n{code}\nPY"
