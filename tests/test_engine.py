"""Testes do motor de inferencia: disparo, encadeamento e conflito de regras."""

from __future__ import annotations

import pytest

from setrafego.inference.engine import InferenceEngine
from setrafego.inference.knowledge import Condition, Measure, Rule


def make_rule(
    rule_id: str,
    conditions: list[tuple[str, str, object]],
    conclusion: str,
    cf: float,
) -> Rule:
    """Construir uma regra simples para os testes."""
    return Rule(
        id=rule_id,
        assunto="teste",
        all_conditions=tuple(Condition(attr, op, value) for attr, op, value in conditions),
        any_conditions=(),
        conclusion=conclusion,
        cf=cf,
        fonte="teste",
    )


def engine(rules: list[Rule]) -> InferenceEngine:
    return InferenceEngine(rules, {})


def test_regra_dispara_quando_condicao_verdadeira(base_facts):
    rules = [make_rule("T1", [("grau_saturacao", ">=", 0.8)], "congestao", 0.8)]
    result = engine(rules).run(base_facts)
    assert result.beliefs["congestao"] == pytest.approx(0.8)
    assert result.iterations == 2  # 1 com disparo, 1 confirmando ponto fixo


def test_regra_nao_dispara_com_condicao_falsa(base_facts):
    rules = [make_rule("T1", [("grau_saturacao", ">=", 1.5)], "congestao", 0.8)]
    result = engine(rules).run(base_facts)
    assert not result.beliefs


def test_atributo_inexistente_impede_disparo(base_facts):
    rules = [make_rule("T1", [("atributo_inventado", ">", 1)], "conclusao", 0.9)]
    result = engine(rules).run(base_facts)
    assert not result.beliefs


def test_encadeamento_propaga_confianca_do_antecedente(base_facts):
    """Regra B depende da conclusao de A: CF final = CF_B * CF_de_A."""
    rules = [
        make_rule("A", [("grau_saturacao", ">=", 0.8)], "congestao", 0.8),
        make_rule("B", [("congestao", ">=", 0.5)], "reprogramar_timing", 0.7),
    ]
    result = engine(rules).run(base_facts)
    assert result.beliefs["congestao"] == pytest.approx(0.8)
    assert result.beliefs["reprogramar_timing"] == pytest.approx(0.56)
    # A e B disparam na mesma passada: o contexto e atualizado imediatamente.
    assert result.iterations == 2


def test_duas_regras_combinam_cf_na_mesma_conclusao(base_facts):
    rules = [
        make_rule("A", [("grau_saturacao", ">=", 0.8)], "congestao", 0.5),
        make_rule("B", [("fila_max_m", ">", 20)], "congestao", 0.5),
    ]
    result = engine(rules).run(base_facts)
    assert result.beliefs["congestao"] == pytest.approx(0.75)


def test_cf_abaixo_do_limiar_nao_vira_crenca(base_facts):
    rules = [make_rule("A", [("grau_saturacao", ">=", 0.8)], "congestao", 0.15)]
    result = engine(rules).run(base_facts)
    assert not result.beliefs


def test_recomendacoes_ordenadas_por_prioridade(base_facts):
    rules = [make_rule("A", [("grau_saturacao", ">=", 0.8)], "congestao", 0.8)]
    measures = {
        "congestao": [
            Measure(name="Sinalizar", custo="baixo", prazo="curto", eficacia=0.4),
            Measure(name="Reprogramar semáforo", custo="baixo", prazo="curto", eficacia=0.9),
        ]
    }
    result = InferenceEngine(rules, measures).run(base_facts)
    assert result.recommendations[0].name == "Reprogramar semáforo"
    assert result.recommendations[0].priority == "alta"


def test_max_iterations_evita_loop(base_facts):
    rules = [make_rule("A", [("grau_saturacao", ">=", 0.1)], "conclusao", 0.9)]
    result = InferenceEngine(rules, {}, max_iterations=1).run(base_facts)
    assert result.iterations == 1
