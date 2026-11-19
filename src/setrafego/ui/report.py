"""Relatorio em texto plano produzido pelo sistema."""

from __future__ import annotations

import textwrap

from setrafego.inference.engine import Result
from setrafego.inference.explain import explain

BAR = "=" * 72


def _wrap(text: str, width: int = 72) -> str:
    return "\n".join(textwrap.wrap(text, width))


def render_report(result: Result, show_explanation: bool = False) -> str:
    """Montar o relatorio de diagnostico e recomendacoes."""
    lines = [BAR, "SE-TRAFEGO - DIAGNOSTICO DE INTERSECAO SEMAFORIZADA", BAR]

    lines.append("Fatos derivados (metainferencia):")
    for key, value in result.derived.items():
        lines.append(f"  {key}: {value}")
    lines.append("")

    if not result.diagnoses:
        lines.append("Nenhum diagnostico atingiu o limiar de confiança do sistema.")
    else:
        lines.append("Diagnostico:")
        for index, diagnosis in enumerate(result.diagnoses, start=1):
            lines.append(
                f"  {index}. {diagnosis.conclusion} "
                f"- confiança {diagnosis.cf:.2f} ({diagnosis.confidence_label}) "
                f"[regras: {', '.join(diagnosis.rules)}]"
            )
    lines.append("")

    if result.recommendations:
        lines.append("Recomendacoes (por prioridade):")
        for index, rec in enumerate(result.recommendations, start=1):
            lines.append(
                f"  {index}. [{rec.priority}] {rec.name} "
                f"(custo {rec.custo}, prazo {rec.prazo}, score {rec.score:.2f})"
            )
            if rec.observacao:
                lines.append(f"      {_wrap(rec.observacao, 68)}")
    else:
        lines.append("Nenhuma medida recomendada para este caso.")
    lines.append("")

    lines.append(
        f"Inferencia executada em {result.iterations} ciclo(s), "
        f"{len(result.firings)} regra(s) disparada(s)."
    )

    if show_explanation:
        lines.append("")
        lines.append("CADEIA DE RACIOCINIO (por que o sistema concluiu isso)")
        lines.extend(explain(result))

    return "\n".join(lines)
