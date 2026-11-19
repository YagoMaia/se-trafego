"""Fatos derivados a partir dos fatos observados (metainferencia numerica).

Estas formulas sao o conhecimento de dominio consolidado (Webster, HCM) e servem
de exemplo de como um sistema especialista transforma observacao bruta em fatos
de maior nivel, sobre os quais as regras de produção sao avaliadas.
"""

from __future__ import annotations

from typing import Any

PASSO_PEDESTRE_MS = 1.2
TEMPO_INICIO_TRAVESSIA_S = 3.0
CICLO_MAX_PRATICO_S = 180.0
Y_MAX_WEBSTER = 0.95

LOS_LIMITS = (
    (10.0, "A"),
    (20.0, "B"),
    (35.0, "C"),
    (55.0, "D"),
    (80.0, "E"),
)

DERIVED_NAMES = (
    "grau_saturacao",
    "ciclo_webster_s",
    "excesso_ciclo_s",
    "verde_pedestre_necessario_s",
    "deficit_verde_pedestre_s",
    "los_semaforica",
    "participacao_pedestre_acidentes",
)

DERIVED_INPUTS = {
    "grau_saturacao": {"volume_veiculos_veh_h", "capacidade_veh_h"},
    "ciclo_webster_s": {"tempo_perdas_s", "n_fases", "grau_saturacao"},
    "excesso_ciclo_s": {"ciclo_atual_s", "ciclo_webster_s"},
    "verde_pedestre_necessario_s": {"largura_travessia_m"},
    "deficit_verde_pedestre_s": {"verde_pedestre_necessario_s", "verde_principal_s"},
    "los_semaforica": {"delay_medio_s"},
    "participacao_pedestre_acidentes": {"acidentes_com_pedestre", "acidentes_5anos"},
}


def grau_saturacao(volume_veh_h: float, capacidade_veh_h: float) -> float:
    """Relacao volume/capacidade (v/c) da abordagem critica."""
    if capacidade_veh_h <= 0:
        return 0.0
    return volume_veh_h / capacidade_veh_h


def ciclo_webster_s(tempo_perdas_s: float, n_fases: int, y: float) -> float:
    """Ciclo otimizado pela formula de Webster (1958), limitado a 180 s.

    Webster diverge quando y se aproxima de 1; na pratica, acima de 180 s o
    problema deixou de ser de timing e passou a ser de capacidade.
    """
    y_eff = min(max(y, 0.0), Y_MAX_WEBSTER)
    ciclo = (3.0 * tempo_perdas_s + 2.0 * (n_fases - 1)) / (1.0 - y_eff)
    return min(ciclo, CICLO_MAX_PRATICO_S)


def verde_pedestre_necessario_s(largura_travessia_m: float) -> float:
    """Tempo minimo de verde para uma travessia segura de pedestres."""
    return TEMPO_INICIO_TRAVESSIA_S + largura_travessia_m / PASSO_PEDESTRE_MS


def nivel_servicio(delay_medio_s: float) -> str:
    """Nivel de servicio (LOS) pelo atraso medio, conforme criterios do HCM."""
    for limit, los in LOS_LIMITS:
        if delay_medio_s <= limit:
            return los
    return "F"


def derive_facts(facts: dict[str, Any]) -> dict[str, Any]:
    """Acrescentar aos fatos observados os fatos calculados pelo dominio."""
    derived: dict[str, Any] = {}
    y = grau_saturacao(facts["volume_veiculos_veh_h"], facts["capacidade_veh_h"])
    derived["grau_saturacao"] = round(y, 3)
    derived["ciclo_webster_s"] = round(
        ciclo_webster_s(facts["tempo_perdas_s"], facts["n_fases"], y), 1
    )
    derived["excesso_ciclo_s"] = round(facts["ciclo_atual_s"] - derived["ciclo_webster_s"], 1)
    derived["verde_pedestre_necessario_s"] = round(
        verde_pedestre_necessario_s(facts["largura_travessia_m"]), 1
    )
    derived["deficit_verde_pedestre_s"] = round(
        max(0.0, derived["verde_pedestre_necessario_s"] - facts["verde_principal_s"]), 1
    )
    derived["los_semaforica"] = nivel_servicio(facts["delay_medio_s"])
    derived["participacao_pedestre_acidentes"] = round(
        facts["acidentes_com_pedestre"] / max(facts["acidentes_5anos"], 1), 3
    )
    return derived
