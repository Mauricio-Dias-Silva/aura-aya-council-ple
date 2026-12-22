# Roadmap dos 10 Passos — Rumo ao Topo no PLE (`aura-aya-council-ple`)

Este documento separa com honestidade técnica o que já foi **implementado e testado** no repositório (Passos 1–6) e o que depende de **execução real no avaliador/API oficial** (Passos 7–10).

## Já Implementado e Testado Localmente (Passos 1–6)

1. **Correção do bug crítico `TASK_TOOLS` (`serve.py`)**
   - Antes, `audit_deliverables` existia no `task_mcp.py`, mas **não** estava em `TASK_TOOLS` (não carregava como `eager: True`). Agora todas as 6 ferramentas (`shell`, `read_file`, `write_file`, `edit_file`, `index_workspace`, `audit_deliverables`) carregam no passo 1.
2. **Tool `index_workspace` em Python stdlib Linux-safe (`runtime_gate.py` + `task_mcp.py`)**
   - Traz a filosofia do RepoMap + Grafo de referências AYA sem nenhuma dependência Win32.
   - Em 1 chamada, mapeia arquivos, `*/output/`, templates (`design_record.json`), chaves JSON, cabeçalhos CSV, símbolos Python e referências cruzadas de normas (`ASCE`, `NFPA`, `NEC`, `ASHRAE`, `IBC`, `ACI`, `AISC`, `ASTM`, `E119`, `IEEE`, `ANSI`).
3. **`audit_deliverables` endurecido (`runtime_gate.py` + `task_mcp.py`)**
   - Auto-descobre `*/output/` quando chamado sem `paths`.
   - Checa existência, tamanho > 0, CRC de ZIP, contaminação (`project/`/`input/`), `design_record.json` inválido ou com `NaN`/`Infinity`, consistência de colunas CSV, `py_compile`, `ifcopenshell`, placeholders (`TODO/TBD/FIXME/XXX`) e mistura imperial ↔ métrico sem fator de conversão.
4. **Runtime Post-Turn Audit Gate determinístico dentro de `solve()` (`serve.py`)**
   - O maior salto de confiabilidade: **fora da cabeça do LLM**, antes de encerrar a execução, `serve.py` executa `session.exec(runtime_gate.build_runtime_audit_command(...))` direto no container.
   - Se faltar entregável ou houver erro rígido (ZIP corrompido, JSON com `NaN`, sintaxe Python quebrada), reabre automaticamente a conversa com o relatório exato do erro para o agente corrigir antes de finalizar.
5. **Mandato `Single Source of Truth` + Inspeção Visual (`serve.py`)**
   - Obriga o fluxo `calc_model.py` → `results.json` → entregáveis (evita divergência entre texto, tabela e DXF/IFC) e inspeção visual via `read_file` para PDF/DXF/PNG renderizados.
6. **Suíte determinística de testes (`test_harness.py`)**
   - Verifica `py_compile`, alinhamento 1:1 entre `TASK_TOOLS` / `task_mcp.TOOLS` / `HANDLERS`, formatação do prompt `AGENT`, injeção real de falhas no `runtime_gate` (diretório vazio, ZIP com `project/`, JSON com `NaN`, `.py` quebrado, CSV irregular, placeholders, mistura de unidades) e indexação sintética do `index_workspace`.

---

## Próximos 4 Passos (Execução Real / Alto ROI para Buscar Top Tier)

7. **Baseline real + A/B dos melhores modelos oficiais (`docs/models.md`)**
   - Os 6 artefatos atuais em `artifacts/manifest.json` rodaram com `qwen2.5-3b` (4) e `gemini-4-hydrogen` (2) — **nenhum** rodou com `google-cloud/gemini-4-argon`.
   - Executar as 6 tarefas públicas com `--artifacts` comparando:
     - `google-cloud/gemini-4-argon` (`AGY_EFFORT: "high"`)
     - `google-cloud/claude-opus-5-5`
   - Decidir o modelo final com métrica real de reward, não no chute.
8. **Pacote de verificadores de domínio automáticos (`verify_domain/`)**
   - Plugins stdlib opcionais acionados por extensão dentro do container:
     - Estrutural: checagem de equilíbrio de forças, combinações ASCE 7 e limites de flecha/cisalhamento.
     - MEP/BIM: folgas AABB em `.ifc` (`ifcopenshell`), conectividade de grafo e cobertura de racks.
     - Revisão de prancha/PDF: diff visual entre revisão anterior e nova (contagem de páginas, dimensões e texto extraído).
9. **Orçamento adaptativo de tempo/passos com telemetria por fase**
   - Medir `elapsed / agent_timeout_sec` a cada resumo de rodada e ajustar a instrução de retomada em faixas (55% = salvar rascunho v1; 75% = travar escopo e auditar; 88% = fechar entregáveis).
10. **Gate final de submissão no Kaggle (`kit check` + reprodutibilidade + Writeup)**
    - Rodar `uv run python -m kit check .`, validar que nenhum segredo/arquivo temporário está rastreado no git, anexar resultados reais do Passo 7 em `WRITEUP_COMPETICAO_AURA_AYA.md` e travar tag de submissão.
