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

"""Deterministic, zero-dependency runtime audit & workspace indexer for PLE.

Used in two places inside the Linux container (stdlib only, no Win32 APIs):
1. `task_mcp.py`: exposes `index_workspace` and enhanced `audit_deliverables`.
2. `serve.py`: runs `build_runtime_audit_command()` after an agent turn via
   `session.exec(...)` so missing/corrupt deliverables trigger an automatic
   repair retry outside the LLM's control.
"""

from __future__ import annotations

import json
import re
from typing import Any

# Embedded Python snippet executed inside the remote Linux task container.
# Keeps everything 100% stdlib and outputs a single parseable marker line:
#   AURA_AUDIT_JSON={...}
_RUNTIME_AUDIT_BODY = r"""
import csv, glob, io, json, math, os, py_compile, re, sys, zipfile

WORKDIR = __WORKDIR__
EXPLICIT_PATHS = __EXPLICIT_PATHS__
IGNORE_DIRS = {'.git', '__pycache__', 'node_modules', '.venv', 'venv', '.pytest_cache'}
PLACEHOLDER_RE = re.compile(r'\b(TODO|TBD|FIXME|XXX|PLACEHOLDER)\b', re.IGNORECASE)
STUB_RE = re.compile(r'(submission stub\s*[—–-]\s*replace|dc_model submission stub was never replaced|raise\s+NotImplementedError\b)', re.IGNORECASE)
IMP_RE = re.compile(r'\b(kips?|psf|psi|ksi|ft|lbs?)\b', re.IGNORECASE)
MET_RE = re.compile(r'\b(kN|MPa|kPa|Pa|kgf|mm)\b')
CONV_RE = re.compile(r'(convert|conversion|convers[aã]o|1\s*kip\s*=|1\s*ft\s*=|4\.448|47\.88|0\.3048)', re.IGNORECASE)

def _check_json_numbers(obj, path='$'):
    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return f'non-finite float at {path}'
    if isinstance(obj, dict):
        for k, v in obj.items():
            err = _check_json_numbers(v, f'{path}.{k}')
            if err:
                return err
    elif isinstance(obj, list):
        for i, v in enumerate(obj[:500]):
            err = _check_json_numbers(v, f'{path}[{i}]')
            if err:
                return err
    return None

def _audit_one(p, errors, warnings, checked):
    if not os.path.exists(p):
        errors.append(f'MISSING: {p}')
        return
    if os.path.isdir(p):
        return
    if os.path.basename(p) in ('.keep', '.gitkeep'):
        return
    sz = os.path.getsize(p)
    checked.append({'path': p, 'bytes': sz})
    if sz == 0:
        errors.append(f'EMPTY_FILE: {p}')
        return
    low = p.lower()
    if low.endswith('.zip'):
        try:
            with zipfile.ZipFile(p, 'r') as z:
                bad = z.testzip()
                if bad:
                    errors.append(f'ZIP_CRC_ERROR: {bad} in {p}')
                names = z.namelist()
                if not names:
                    errors.append(f'ZIP_EMPTY: {p}')
                if any(n.startswith(('project/', 'input/')) for n in names):
                    errors.append(f'RAW_INPUT_IN_ZIP: {p} contains project/ or input/')
                for zn in names:
                    if zn.lower().endswith('design_record.json'):
                        try:
                            data = json.loads(z.read(zn))
                            nf = _check_json_numbers(data)
                            if nf:
                                errors.append(f'ZIP_JSON_NONFINITE: {zn} ({nf}) in {p}')
                        except Exception as je:
                            errors.append(f'ZIP_JSON_INVALID: {zn} ({je}) in {p}')
        except Exception as e:
            errors.append(f'ZIP_OPEN_ERROR: {p} ({e})')
    elif low.endswith('.json'):
        try:
            with open(p, encoding='utf-8') as f:
                data = json.load(f)
            nf = _check_json_numbers(data)
            if nf:
                errors.append(f'JSON_NONFINITE: {p} ({nf})')
        except Exception as e:
            errors.append(f'JSON_INVALID: {p} ({e})')
    elif low.endswith('.csv') and sz <= 2 * 1024 * 1024:
        try:
            with open(p, encoding='utf-8', errors='replace', newline='') as f:
                rows = list(csv.reader(f))
            if rows:
                expected = len(rows[0])
                for idx, row in enumerate(rows[1:200], start=2):
                    if row and len(row) != expected:
                        warnings.append(f'CSV_RAGGED_ROW: {p}:{idx} has {len(row)} cols, expected {expected}')
                        break
        except Exception as e:
            warnings.append(f'CSV_READ_WARN: {p} ({e})')
    elif low.endswith('.py'):
        try:
            py_compile.compile(p, doraise=True)
        except Exception as e:
            errors.append(f'PY_SYNTAX_ERROR: {p} ({e})')
        if sz <= 512 * 1024:
            try:
                _src = open(p, encoding='utf-8', errors='replace').read()
                if 'ifcopenshell.api.run' in _src:
                    # Generic check for common ifcopenshell.api.run kwarg mistakes (e.g. system.add_system(..., name=...))
                    if re.search(r'ifcopenshell\.api\.run\s*\(\s*[\'"]system\.add_system[\'"][^)]*\bname\s*=', _src):
                        errors.append(
                            f'IFC_API_BAD_KWARG: {p} passes name= to ifcopenshell.api.run("system.add_system", ...); '
                            f'set sys.Name = "..." after creation instead (or verify against installed ifcopenshell signature).'
                        )
            except Exception:
                pass
    elif low.endswith('.ifc'):
        # Zero-dependency raw STEP text checks (work even when ifcopenshell is absent).
        if sz <= 50 * 1024 * 1024:
            try:
                _raw_ifc = open(p, encoding='utf-8', errors='replace').read()
                if not re.search(r'\bIFCBUILDING\s*\(', _raw_ifc, re.IGNORECASE):
                    errors.append(f'IFC_MISSING_BUILDING: {p} contains 0 IfcBuilding entities')
            except Exception as _re:
                warnings.append(f'IFC_RAW_CHECK_WARN: {p} ({_re})')
        try:
            import ifcopenshell
            m = ifcopenshell.open(p)
            _ = len(list(m))
            try:
                import ifcopenshell.validate as _ifc_val
                _vlog = _ifc_val.json_logger()
                _ifc_val.validate(m, _vlog, express_rules=True)
                if _vlog.statements:
                    _msgs = [str(s.get('message', s))[:160] for s in _vlog.statements[:3]]
                    errors.append(f'IFC_EXPRESS_INVALID: {p} has {len(_vlog.statements)} schema/EXPRESS violations: {_msgs}')
            except Exception:
                pass
            try:
                import time as _t
                import ifcopenshell.geom as _geom
                _t0 = _t.monotonic()
                _s = _geom.settings()
                _s.set(_s.USE_WORLD_COORDS, True)
                _route_cls = ('IfcPipeSegment', 'IfcCableSegment', 'IfcCableCarrierSegment', 'IfcDuctSegment', 'IfcFlowSegment')
                _obs_cls = ('IfcColumn', 'IfcBeam', 'IfcFurniture', 'IfcUnitaryEquipment', 'IfcElectricAppliance', 'IfcFireSuppressionTerminal')
                _items = []
                for _cls in (_route_cls + _obs_cls):
                    for _el in m.by_type(_cls):
                        if len(_items) >= 1200 or (_t.monotonic() - _t0) > 15.0:
                            break
                        try:
                            _sh = _geom.create_shape(_s, _el)
                            _v = _sh.geometry.verts
                            if not _v or len(_v) < 3:
                                continue
                            _xs, _ys, _zs = _v[0::3], _v[1::3], _v[2::3]
                            _items.append((
                                _cls,
                                getattr(_el, 'Name', None) or str(_el.id()),
                                (min(_xs), min(_ys), min(_zs)),
                                (max(_xs), max(_ys), max(_zs)),
                            ))
                        except Exception:
                            pass
                # 1) Hard 3D AABB clash check (exact count + top 12 pairs with overlap depth & XYZ center)
                _clashes = []
                _clash_total = 0
                _tol = 0.005  # 5mm in metres (USE_WORLD_COORDS outputs metres)
                for _i in range(len(_items)):
                    _c1, _n1, _lo1, _hi1 = _items[_i]
                    if _c1 not in _route_cls:
                        continue
                    for _j in range(len(_items)):
                        if _i == _j:
                            continue
                        _c2, _n2, _lo2, _hi2 = _items[_j]
                        if _c2 == _c1:
                            continue
                        if _c2 in _route_cls and _j < _i:
                            continue
                        _ox = min(_hi1[0], _hi2[0]) - max(_lo1[0], _lo2[0])
                        _oy = min(_hi1[1], _hi2[1]) - max(_lo1[1], _lo2[1])
                        _oz = min(_hi1[2], _hi2[2]) - max(_lo1[2], _lo2[2])
                        if _ox > _tol and _oy > _tol and _oz > _tol:
                            _clash_total += 1
                            if len(_clashes) < 12:
                                _cx = 0.5 * (max(_lo1[0], _lo2[0]) + min(_hi1[0], _hi2[0]))
                                _cy = 0.5 * (max(_lo1[1], _lo2[1]) + min(_hi1[1], _hi2[1]))
                                _cz = 0.5 * (max(_lo1[2], _lo2[2]) + min(_hi1[2], _hi2[2]))
                                _ov_mm = int(round(min(_ox, _oy, _oz) * 1000))
                                _clashes.append(f'{_c1}:{_n1}<->{_c2}:{_n2} (ov={_ov_mm}mm @ {_cx:.2f},{_cy:.2f},{_cz:.2f}m)')
                if _clash_total:
                    errors.append(f'IFC_3D_CLASH: {p} has {_clash_total} hard 3D overlaps: {_clashes[:10]}')

                # 2) Generic MEP network connectivity check (250mm joint tolerance)
                def _aabb_gap(a_lo, a_hi, b_lo, b_hi):
                    dx = max(0.0, max(a_lo[0] - b_hi[0], b_lo[0] - a_hi[0]))
                    dy = max(0.0, max(a_lo[1] - b_hi[1], b_lo[1] - a_hi[1]))
                    dz = max(0.0, max(a_lo[2] - b_hi[2], b_lo[2] - a_hi[2]))
                    return math.sqrt(dx * dx + dy * dy + dz * dz)

                _joint_tol = 0.25  # 250mm
                for _svc in ('IfcPipeSegment', 'IfcCableCarrierSegment', 'IfcCableSegment', 'IfcDuctSegment'):
                    _seg_items = [it for it in _items if it[0] == _svc]
                    if len(_seg_items) < 2:
                        continue
                    _n = len(_seg_items)
                    _parent = list(range(_n))
                    def _find(x):
                        while _parent[x] != x:
                            _parent[x] = _parent[_parent[x]]
                            x = _parent[x]
                        return x
                    for _a in range(_n):
                        for _b in range(_a + 1, _n):
                            if _aabb_gap(_seg_items[_a][2], _seg_items[_a][3], _seg_items[_b][2], _seg_items[_b][3]) <= _joint_tol:
                                _ra, _rb = _find(_a), _find(_b)
                                if _ra != _rb:
                                    _parent[_rb] = _ra
                    _comps = {}
                    for _a in range(_n):
                        _comps.setdefault(_find(_a), []).append(_seg_items[_a])
                    if len(_comps) > 1:
                        _desc = []
                        for _members in sorted(_comps.values(), key=len)[:4]:
                            _m0 = _members[0]
                            _mx = 0.5 * (_m0[2][0] + _m0[3][0])
                            _my = 0.5 * (_m0[2][1] + _m0[3][1])
                            _mz = 0.5 * (_m0[2][2] + _m0[3][2])
                            _desc.append(f'size={len(_members)}({_m0[1]} @ {_mx:.2f},{_my:.2f},{_mz:.2f}m)')
                        warnings.append(f'IFC_DISCONNECTED_NETWORK: {p} {_svc} has {len(_comps)} disconnected components: {_desc}')

                # 3) Generic equipment-to-pipe/duct reach check (1.0m tolerance)
                _equip_items = [it for it in _items if it[0] == 'IfcUnitaryEquipment']
                _hyd_items = [it for it in _items if it[0] in ('IfcPipeSegment', 'IfcDuctSegment')]
                if _equip_items and _hyd_items:
                    _unreached = []
                    for _eq in _equip_items:
                        _dmin = min(_aabb_gap(_eq[2], _eq[3], _h[2], _h[3]) for _h in _hyd_items)
                        if _dmin > 1.0:
                            _ex = 0.5 * (_eq[2][0] + _eq[3][0])
                            _ey = 0.5 * (_eq[2][1] + _eq[3][1])
                            _unreached.append(f'{_eq[1]} (gap={_dmin:.2f}m @ {_ex:.2f},{_ey:.2f}m)')
                    if _unreached:
                        errors.append(f'IFC_UNREACHED_EQUIPMENT: {p} has {len(_unreached)} IfcUnitaryEquipment >1.0m from pipe/duct: {_unreached[:8]}')
            except Exception:
                pass
        except ImportError:
            warnings.append(f'IFC_CHECK_SKIPPED: ifcopenshell missing for {p}')
        except Exception as e:
            errors.append(f'IFC_INVALID: {p} ({e})')
    elif low.endswith('.xlsx'):
        try:
            with zipfile.ZipFile(p, 'r') as z:
                bad = z.testzip()
                if bad:
                    errors.append(f'XLSX_CRC_ERROR: {bad} in {p}')
                names = set(z.namelist())
                if '[Content_Types].xml' not in names or 'xl/workbook.xml' not in names:
                    errors.append(f'XLSX_INVALID_STRUCTURE: {p}')
                else:
                    ferr_re = re.compile(r'#(REF!|DIV/0!|VALUE!|NAME\?|N/A|NUM!)')
                    for zn in sorted(names):
                        if zn.startswith('xl/worksheets/') and zn.endswith('.xml'):
                            xml_txt = z.read(zn).decode('utf-8', errors='ignore')
                            hits = sorted(set(ferr_re.findall(xml_txt)))
                            if hits:
                                errors.append(f'XLSX_FORMULA_ERRORS: {p} ({zn}) has {hits}')
        except Exception as e:
            errors.append(f'XLSX_OPEN_ERROR: {p} ({e})')
    elif low.endswith('.pdf'):
        try:
            with open(p, 'rb') as f:
                head = f.read(16)
                tail_pos = max(0, sz - 2048)
                f.seek(tail_pos)
                tail = f.read(2048)
            if not head.startswith(b'%PDF-'):
                errors.append(f'PDF_BAD_HEADER: {p}')
            if b'%%EOF' not in tail:
                errors.append(f'PDF_TRUNCATED: missing %%EOF in {p}')
        except Exception as e:
            errors.append(f'PDF_CHECK_ERROR: {p} ({e})')
    elif low.endswith('.dxf') and sz <= 10 * 1024 * 1024:
        try:
            raw_dxf = open(p, encoding='utf-8', errors='replace').read()
            lines = [ln.strip() for ln in raw_dxf.splitlines()]
            sec_cnt = sum(1 for ln in lines if ln == 'SECTION')
            end_cnt = sum(1 for ln in lines if ln == 'ENDSEC')
            if sec_cnt == 0 or sec_cnt != end_cnt:
                errors.append(f'DXF_UNBALANCED_SECTIONS: {p} (SECTION={sec_cnt}, ENDSEC={end_cnt})')
            if 'EOF' not in lines[-10:]:
                errors.append(f'DXF_MISSING_EOF: {p}')
        except Exception as e:
            errors.append(f'DXF_CHECK_ERROR: {p} ({e})')
    elif low.endswith('.png'):
        try:
            with open(p, 'rb') as f:
                hdr = f.read(24)
            if not hdr.startswith(b'\x89PNG\r\n\x1a\n') or len(hdr) < 24:
                errors.append(f'PNG_BAD_HEADER: {p}')
            else:
                w = int.from_bytes(hdr[16:20], 'big')
                h = int.from_bytes(hdr[20:24], 'big')
                if w < 16 or h < 16:
                    warnings.append(f'PNG_TINY_DIMENSIONS: {p} is {w}x{h}px')
        except Exception as e:
            warnings.append(f'PNG_CHECK_WARN: {p} ({e})')
    if low.endswith(('.md', '.txt', '.json', '.csv', '.py', '.yaml', '.yml')) and sz <= 2 * 1024 * 1024:
        try:
            raw_t = open(p, encoding='utf-8', errors='replace').read()
            if STUB_RE.search(raw_t):
                errors.append(f'UNREPLACED_STUB: {p} still contains template stub code')
            ph = sorted(set(x.upper() for x in PLACEHOLDER_RE.findall(raw_t)))
            if ph:
                warnings.append(f'PLACEHOLDERS: {p} contains {ph}')
            if IMP_RE.search(raw_t) and MET_RE.search(raw_t) and not CONV_RE.search(raw_t):
                warnings.append(f'MIXED_UNITS: {p} mixes imperial and metric without explicit conversion note')
        except Exception as we:
            warnings.append(f'TEXT_AUDIT_WARN: {p} ({we})')

out_dirs = sorted(set(
    d for d in (
        glob.glob(os.path.join(WORKDIR, 'output'))
        + glob.glob(os.path.join(WORKDIR, '*', 'output'))
        + glob.glob(os.path.join(WORKDIR, '*', '*', 'output'))
        + glob.glob(os.path.join(WORKDIR, 'submission'))
        + glob.glob(os.path.join(WORKDIR, '*', 'submission'))
        + glob.glob(os.path.join(WORKDIR, '*', '*', 'submission'))
    )
    if os.path.isdir(d)
))

targets = list(EXPLICIT_PATHS)
if not targets:
    for d in out_dirs:
        for root, dirs, files in os.walk(d):
            dirs[:] = [x for x in dirs if x not in IGNORE_DIRS]
            for fn in sorted(files):
                if fn.endswith('.pyc') or fn in ('.keep', '.gitkeep'):
                    continue
                targets.append(os.path.join(root, fn))
                if len(targets) >= 80:
                    break

errors, warnings, checked = [], [], []
for p in targets:
    _audit_one(p, errors, warnings, checked)

# Template schema diff: if a reference design_record.json exists outside output/,
# verify any produced design_record.json (standalone or inside ZIP) keeps all keys.
ref_keys = set()
for root, dirs, fnames in os.walk(WORKDIR):
    dirs[:] = [x for x in dirs if x not in IGNORE_DIRS and x not in ('output', 'submission')]
    for fn in fnames:
        if fn.lower() == 'design_record.json':
            try:
                rd = json.load(open(os.path.join(root, fn), encoding='utf-8'))
                if isinstance(rd, dict):
                    ref_keys.update(rd.keys())
            except Exception:
                pass
if ref_keys:
    for p in targets:
        pl = p.lower()
        if pl.endswith('design_record.json') and os.path.isfile(p):
            try:
                dd = json.load(open(p, encoding='utf-8'))
                if isinstance(dd, dict):
                    miss = sorted(ref_keys - set(dd.keys()))
                    if miss:
                        errors.append(f'MISSING_TEMPLATE_KEYS: {p} missing {miss[:15]}')
            except Exception:
                pass
        elif pl.endswith('.zip') and os.path.isfile(p):
            try:
                with zipfile.ZipFile(p, 'r') as z:
                    for zn in z.namelist():
                        if zn.lower().endswith('design_record.json'):
                            dd = json.loads(z.read(zn))
                            if isinstance(dd, dict):
                                miss = sorted(ref_keys - set(dd.keys()))
                                if miss:
                                    errors.append(f'MISSING_TEMPLATE_KEYS: {p}:{zn} missing {miss[:15]}')
            except Exception:
                pass

non_empty = [c for c in checked if c['bytes'] > 0]
if not EXPLICIT_PATHS and out_dirs and not non_empty:
    errors.append(f'NO_OUTPUT_DELIVERABLES: discovered output dirs {out_dirs} contain 0 non-empty files')
elif not EXPLICIT_PATHS and not out_dirs and not non_empty:
    warnings.append(f'NO_OUTPUT_DIR_FOUND: no */output/ directory under {WORKDIR}')

report = {
    'ok': len(errors) == 0,
    'workdir': WORKDIR,
    'discovered_output_dirs': out_dirs,
    'checked_count': len(checked),
    'non_empty_count': len(non_empty),
    'errors': errors[:30],
    'warnings': warnings[:30],
    'files': checked[:30],
}
print('AURA_AUDIT_JSON=' + json.dumps(report, ensure_ascii=False))
sys.exit(0 if report['ok'] else 1)
"""

_INDEX_BODY = r"""
import ast, csv, json, os, re, sys

WORKDIR = __WORKDIR__
MAX_FILES = __MAX_FILES__
IGNORE_DIRS = {'.git', '__pycache__', 'node_modules', '.venv', 'venv', '.pytest_cache'}
CODE_REF_RE = re.compile(
    r'\b(ASCE\s*7(?:-\d{2})?|NFPA\s*\d+|NEC\s*\d*|ASHRAE\s*\d+(?:\.\d+)?|'
    r'IBC\s*\d*|ACI\s*318|AISC\s*\d*|ASTM\s*[A-Z]\d+|E119|IEEE\s*\d+|ANSI\s*[A-Z0-9.-]+)\b'
)

files = []
output_dirs = []
code_graph = {}
templates = []

for root, dirs, fnames in os.walk(WORKDIR):
    dirs[:] = sorted(d for d in dirs if d not in IGNORE_DIRS)
    rel_root = os.path.relpath(root, WORKDIR)
    if os.path.basename(root) in ('output', 'submission'):
        output_dirs.append(root)
    for fn in sorted(fnames):
        if len(files) >= MAX_FILES:
            break
        full = os.path.join(root, fn)
        try:
            sz = os.path.getsize(full)
        except OSError:
            continue
        low = fn.lower()
        info = {'path': full, 'rel': os.path.relpath(full, WORKDIR), 'bytes': sz}
        if 'design_record' in low or 'template' in low or 'submission' in low:
            templates.append(full)
        if sz <= 512 * 1024:
            if low.endswith('.json'):
                try:
                    data = json.load(open(full, encoding='utf-8'))
                    if isinstance(data, dict):
                        info['json_keys'] = list(data.keys())[:20]
                    elif isinstance(data, list):
                        info['json_list_len'] = len(data)
                except Exception:
                    info['json_error'] = True
            elif low.endswith('.csv'):
                try:
                    with open(full, encoding='utf-8', errors='replace', newline='') as f:
                        header = next(csv.reader(f), None)
                    if header:
                        info['csv_headers'] = [h[:40] for h in header[:20]]
                except Exception:
                    pass
            elif low.endswith('.py'):
                try:
                    src = open(full, encoding='utf-8', errors='replace').read()
                    tree = ast.parse(src)
                    syms = [
                        n.name for n in tree.body
                        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                    ]
                    if syms:
                        info['py_symbols'] = syms[:20]
                except Exception:
                    pass
            elif low.endswith(('.md', '.txt')):
                try:
                    src = open(full, encoding='utf-8', errors='replace').read()
                    heads = [ln.strip()[:80] for ln in src.splitlines() if ln.lstrip().startswith('#')]
                    if heads:
                        info['headings'] = heads[:12]
                    refs = sorted(set(CODE_REF_RE.findall(src)))
                    if refs:
                        info['code_refs'] = refs[:15]
                        for r in refs:
                            code_graph.setdefault(r, []).append(info['rel'])
                except Exception:
                    pass
        files.append(info)

summary = {
    'workdir': WORKDIR,
    'total_indexed': len(files),
    'truncated': len(files) >= MAX_FILES,
    'output_dirs': sorted(output_dirs),
    'key_templates': sorted(set(templates))[:25],
    'standards_cross_ref': {k: sorted(set(v))[:10] for k, v in sorted(code_graph.items())},
    'files': files,
}
print(json.dumps(summary, indent=2, ensure_ascii=False))
"""


def build_runtime_audit_script(
    workdir: str, explicit_paths: list[str] | None = None
) -> str:
  """Returns standalone stdlib Python code that audits deliverables."""
  return (
      _RUNTIME_AUDIT_BODY.replace("__WORKDIR__", json.dumps(workdir))
      .replace("__EXPLICIT_PATHS__", json.dumps(explicit_paths or []))
  )


def build_runtime_audit_command(
    workdir: str, explicit_paths: list[str] | None = None
) -> str:
  """Returns a bash command invoking the stdlib deliverable auditor."""
  script = build_runtime_audit_script(workdir, explicit_paths)
  return f"python3 - <<'PY'\n{script}\nPY"


def build_index_workspace_script(workdir: str, max_files: int = 150) -> str:
  """Returns standalone stdlib Python code that indexes a task workspace."""
  return (
      _INDEX_BODY.replace("__WORKDIR__", json.dumps(workdir))
      .replace("__MAX_FILES__", str(max(10, min(int(max_files), 500))))
  )


def build_index_workspace_command(workdir: str, max_files: int = 150) -> str:
  """Returns a bash command invoking the stdlib workspace indexer."""
  script = build_index_workspace_script(workdir, max_files)
  return f"python3 - <<'PY'\n{script}\nPY"


def parse_audit_output(raw_output: str) -> dict[str, Any] | None:
  """Extracts the `AURA_AUDIT_JSON=...` payload from container exec output."""
  m = re.search(r"AURA_AUDIT_JSON=(\{.*\})", raw_output or "")
  if not m:
    return None
  try:
    data = json.loads(m.group(1))
    return data if isinstance(data, dict) else None
  except ValueError:
    return None


def format_audit_repair_prompt(report: dict[str, Any]) -> str:
  """Builds a concise, high-signal repair prompt from a failed audit report."""
  errors = report.get("errors") or []
  warnings = report.get("warnings") or []
  out_dirs = report.get("discovered_output_dirs") or []
  err_lines = "\n".join(f"- {e}" for e in errors[:12])
  warn_lines = "\n".join(f"- {w}" for w in warnings[:8])
  parts = [
      "AUTOMATED RUNTIME AUDIT FAILED. Before finishing, you MUST fix every hard"
      " error below in the task container and re-verify with"
      " `audit_deliverables`.",
  ]
  if out_dirs:
    parts.append(f"Discovered output directories: {out_dirs}")
  if err_lines:
    parts.append(f"Hard errors (MUST FIX):\n{err_lines}")
  if warn_lines:
    parts.append(f"Warnings (review & fix if real):\n{warn_lines}")
  parts.append(
      "After fixing, confirm all required deliverable files are non-zero,"
      " schema-valid, unit-consistent, and summarize the verified results."
  )
  return "\n\n".join(parts)
