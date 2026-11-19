"""Relatorio Markdown do diagnostico, para o entregavel da disciplina.

O relatorio espelha a estrutura de um laudo de engenharia de trafego:
hechos de entrada, calculos intermediarios, diagnosticos com grau de
confianca, medidas propostas justificadas pela cadeia de raciocinio.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from setrafego.inference.engine import Result
from setrafego.inference.explain import explain

CF_ACCEPT = 0.5


def _table(headers: list[str], rows: list[list[Any]]) -> str:
    """Montar uma tabela Markdown; devolver texto indicando ausencia de linhas."""
    if not rows:
        return "_Nenhum registro._"
    head = "| " + " | ".join(headers) + " |"
    separator = "| " + " | ".join("---" for _ in headers) + " |"
    body = "\n".join("| " + " | ".join(str(cell) for cell in row) + " |" for row in rows)
    return f"{head}\n{separator}\n{body}"


def _format_value(value: Any) -> str:
    """Renderizar valores de fato de forma legível no Markdown."""
    if isinstance(value, bool):
        return "sim" if value else "não"
    if isinstance(value, float):
        return f"{value:g}"
    return str(value)


def render_markdown(result: Result, case_name: str, sources: dict[str, str] | None = None) -> str:
    """Converter o resultado da inferencia em um relatorio Markdown completo."""
    sources = sources or {}
    accepted = [d for d in result.diagnoses if d.cf >= CF_ACCEPT]

    lines = [
        f"# SE-TRAFEGO — Diagnóstico: {case_name}",
        "",
        "## 1. Resumo executivo",
        "",
        f"- Regras avaliadas sobre {len(result.facts)} fatos observados.",
        f"- {len(accepted)} diagnóstico(s) confirmado(s) (CF ≥ {CF_ACCEPT}).",
        f"- {len(result.recommendations)} medida(s) sugerida(s), ordenadas por prioridade.",
        "",
        "## 2. Fatos de entrada",
        "",
        _table(
            ["Atributo", "Valor", "Fonte"],
            [
                [
                    name,
                    _format_value(result.facts[name]),
                    sources.get(name, "informado pelo usuário"),
                ]
                for name in sorted(result.facts)
            ],
        ),
        "",
        "## 3. Fatos derivados (meta-inferência numérica)",
        "",
        _table(
            ["Fato calculado", "Valor"], [[k, _format_value(v)] for k, v in result.derived.items()]
        ),
        "",
        "## 4. Diagnósticos",
        "",
        _table(
            ["#", "Diagnóstico", "Confiança", "Leitura", "Regras que contribuíram"],
            [
                [i, d.conclusion, f"{d.cf:.2f}", d.confidence_label, ", ".join(d.rules)]
                for i, d in enumerate(result.diagnoses, start=1)
            ],
        ),
        "",
        "## 5. Recomendações priorizadas",
        "",
        _table(
            ["#", "Prioridade", "Medida", "Custo", "Prazo", "Eficácia", "Score", "Origem"],
            [
                [
                    i,
                    rec.priority,
                    rec.name,
                    rec.custo,
                    rec.prazo,
                    f"{rec.eficacia:.2f}",
                    f"{rec.score:.2f}",
                    rec.diagnosis,
                ]
                for i, rec in enumerate(result.recommendations, start=1)
            ],
        ),
        "",
        "## 6. Cadeia de raciocínio (explicabilidade)",
        "",
        "```text",
        "\n".join(explain(result)),
        "```",
        "",
        "## 7. Métricas da inferência",
        "",
        f"- Regras disparadas: {len(result.firings)}",
        f"- Ciclos do motor até o ponto fixo: {result.iterations}",
        f"- Diagnósticos adotados (CF ≥ {CF_ACCEPT}): {len(accepted)}",
        "",
    ]
    return "\n".join(lines)


def write_markdown(
    result: Result,
    case_name: str,
    output: Path,
    sources: dict[str, str] | None = None,
) -> Path:
    """Escrever o relatorio Markdown em disco."""
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_markdown(result, case_name, sources), encoding="utf-8")
    return output
