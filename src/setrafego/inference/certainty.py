"""Tratamento da incerteza pelo fator de certeza (CF) no modelo de MYCIN.

Cada regra tem um CF [-1, 1]. Quando varias regras contribuem para a mesma
conclusao, os CFs sao combinados; quando uma regra depende de conclusoes
intermediarias, o CF da regra e multiplicado pela confianca dos antecedentes.
"""

from __future__ import annotations

CF_THRESHOLD = 0.2
CF_MIN = -1.0
CF_MAX = 1.0


def clamp_cf(cf: float) -> float:
    """Limitar o fator de certeza ao intervalo valido."""
    return max(CF_MIN, min(CF_MAX, cf))


def combine_cf(cf1: float, cf2: float) -> float:
    """Combinar dois fatores de certeza que apontam para a mesma conclusao."""
    if cf1 >= 0 and cf2 >= 0:
        return clamp_cf(cf1 + cf2 - cf1 * cf2)
    if cf1 < 0 and cf2 < 0:
        return clamp_cf((cf1 + cf2) / (1 - min(abs(cf1), abs(cf2))))
    return clamp_cf((cf1 + cf2) / (1 - min(abs(cf1), abs(cf2))))


def propagate_cf(rule_cf: float, antecedent_cf: float) -> float:
    """Propagar a certeza dos antecedentes para a conclusao da regra."""
    return clamp_cf(rule_cf * antecedent_cf)


def is_relevant(cf: float) -> bool:
    """Um CF abaixo do limiar do sistema nao deve ser adotado como crenca."""
    return abs(cf) >= CF_THRESHOLD


def confidence_label(cf: float) -> str:
    """Traduzir o CF em uma faixa qualitativa para o relatorio."""
    if cf >= 0.8:
        return "muito provável"
    if cf >= 0.6:
        return "provável"
    if cf >= 0.4:
        return "possível"
    return "baixa confiança"
