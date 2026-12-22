"""
verify_engineering.py — Auditor Automático de Entregáveis, Unidades e Consistência (PLE)
========================================================================================
Roda dentro do container do PLE (zero dependências externas) antes da entrega final:
- Confere se há arquivos de saída não-vazios
- Detecta sinais de mistura perigosa de unidades (kips vs kN, psf vs Pa, ft vs m) sem conversão explícita
- Detecta placeholders inacabados (TODO, TBD, FIXME, XXX)
- Valida JSON/CSV/texto básico e imprime relatório estruturado em JSON
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

PLACEHOLDER_RE = re.compile(r"\b(TODO|TBD|FIXME|XXX|PLACEHOLDER)\b", re.IGNORECASE)
IMPERIAL_RE = re.compile(r"\b(kips?|psf|psi|ksi|ft|lbs?|in\.)\b", re.IGNORECASE)
METRIC_RE = re.compile(r"\b(kN|MPa|kPa|Pa|kgf|m\^2|mm)\b")
CONV_NOTE_RE = re.compile(r"(convert|conversion|convers[aã]o|1\s*kip\s*=|1\s*ft\s*=|4\.448|47\.88|0\.3048)", re.IGNORECASE)


def audit_directory(target_dir: str) -> Dict[str, Any]:
    root = Path(target_dir).resolve()
    if not root.exists():
        return {"ok": False, "error": f"Diretório não encontrado: {root}", "files": []}

    files_report: List[Dict[str, Any]] = []
    warnings: List[str] = []
    total_non_empty = 0

    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        sz = p.stat().st_size
        entry: Dict[str, Any] = {"file": rel, "bytes": sz, "issues": []}
        if sz == 0:
            entry["issues"].append("EMPTY_FILE")
            warnings.append(f"Arquivo vazio: {rel}")
        else:
            total_non_empty += 1

        if p.suffix.lower() in {".md", ".txt", ".json", ".csv", ".py", ".yaml", ".yml"} and sz <= 2 * 1024 * 1024:
            txt = p.read_text(encoding="utf-8", errors="replace")
            if p.suffix.lower() == ".json":
                try:
                    json.loads(txt)
                except Exception as exc:
                    entry["issues"].append(f"INVALID_JSON: {exc}")
                    warnings.append(f"JSON inválido em {rel}: {exc}")

            ph = PLACEHOLDER_RE.findall(txt)
            if ph:
                uniq = sorted(set(x.upper() for x in ph))
                entry["issues"].append(f"PLACEHOLDERS: {uniq}")
                warnings.append(f"Placeholders encontrados em {rel}: {uniq}")

            has_imp = bool(IMPERIAL_RE.search(txt))
            has_met = bool(METRIC_RE.search(txt))
            has_conv = bool(CONV_NOTE_RE.search(txt))
            if has_imp and has_met and not has_conv:
                entry["issues"].append("MIXED_UNITS_NO_CONVERSION_NOTE")
                warnings.append(f"Mistura imperial+métrico sem nota de conversão em {rel}")

        files_report.append(entry)

    return {
        "ok": total_non_empty > 0 and not any("INVALID_JSON" in i or "EMPTY_FILE" in i for f in files_report for i in f["issues"]),
        "total_files": len(files_report),
        "non_empty_files": total_non_empty,
        "warnings_count": len(warnings),
        "warnings": warnings,
        "files": files_report[:50],
    }


def main() -> int:
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    res = audit_directory(target)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
