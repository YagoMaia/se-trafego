"""Explicabilidade: reconstruir a cadeia de raciocinio usada pelo sistema.

Em um sistema especialista, a justificacao e tan importante quanto a conclusao:
ela permite que o engenheiro conferme ou conteste cada inferencia.
"""

from __future__ import annotations

from typing import Any

from setrafego.inference.engine import Firing, Result


def _format_condition(attribute: str, value: Any) -> str:
    if isinstance(value, bool):
        return f"{attribute} = {'sim' if value else 'nao'}"
    if isinstance(value, float):
        return f"{attribute} = {value:g}"
    return f"{attribute} = {value}"


def _firing_line(firing: Firing) -> str:
    premises = " e ".join(_format_condition(attr, value) for attr, value, _cf in firing.premises)
    return (
        f"  [{firing.rule_id}] se {premises} "
        f"-> {firing.conclusion} "
        f"(CF regra {firing.rule_cf:.2f} x antecedente {firing.antecedent_cf:.2f} "
        f"= {firing.contributed_cf:.2f}; acumulado {firing.cf_after:.2f})"
        + (f"  fonte: {firing.fonte}" if firing.fonte else "")
    )


def firings_for(result: Result, conclusion: str) -> list[Firing]:
    """Retornar as regras que contribuiam para uma conclusao."""
    return [firing for firing in result.firings if firing.conclusion == conclusion]


def explain(result: Result, conclusion: str | None = None) -> list[str]:
    """Gerar linhas de explicacao, encadeando conclusoes intermediarias."""
    if conclusion is not None:
        firings = firings_for(result, conclusion)
        if not firings:
            return [f"Nenhuma regra contribuiu para '{conclusion}'."]
        lines = [_firing_line(firing) for firing in firings]
        nested: list[str] = []
        for firing in firings:
            for attribute, _value, _cf in firing.premises:
                if attribute in result.beliefs and attribute != conclusion:
                    nested.append(f"  como '{attribute}' foi inferido anteriormente:")
                    nested.extend(explain(result, attribute))
        return lines + nested

    grouped: dict[str, list[Firing]] = {}
    for firing in result.firings:
        grouped.setdefault(firing.conclusion, []).append(firing)
    lines: list[str] = []
    for diagnosis in result.diagnoses:
        lines.append(f"{diagnosis.conclusion} (confiança {diagnosis.cf:.2f})")
        lines.extend(_firing_line(firing) for firing in grouped.get(diagnosis.conclusion, []))
    return lines
