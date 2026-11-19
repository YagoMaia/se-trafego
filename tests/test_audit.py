"""Testes da auditoria de consistencia da base de conhecimento."""

from __future__ import annotations

from setrafego.inference.audit import audit_files, audit_rules
from setrafego.inference.knowledge import (
    DEFAULT_MEASURES,
    DEFAULT_RULES,
    Condition,
    Rule,
)


def rule(
    rule_id: str, conditions: list[tuple[str, str, object]], conclusion: str, cf: float
) -> Rule:
    """Construir regras sinteticas para a auditoria."""
    return Rule(
        id=rule_id,
        assunto="teste",
        all_conditions=tuple(Condition(a, o, v) for a, o, v in conditions),
        any_conditions=(),
        conclusion=conclusion,
        cf=cf,
    )


def test_base_embarcada_nao_tem_problemas_graves():
    report = audit_files(DEFAULT_RULES, DEFAULT_MEASURES)
    assert report.duplicate_ids == []
    assert report.contradictions == []
    assert report.redundant_rules == []
    assert report.unknown_attributes == {}
    assert report.invalid_cf == []
    assert report.conclusions_without_measures == []
    assert report.empty_conditions == []


def test_base_embarcada_encadeia_em_profundidade():
    report = audit_files(DEFAULT_RULES, DEFAULT_MEASURES)
    assert report.max_chain_depth >= 2


def test_detecta_atributo_inexistente():
    rules = [rule("X1", [("atributo_fantasma", ">", 1)], "conclusao", 0.5)]
    report = audit_rules(rules, {"conclusao": []})
    assert report.unknown_attributes == {"X1": ["atributo_fantasma"]}
    assert report.blocking_count == 1


def test_detecta_cf_invalido_e_regra_vazia():
    rules = [
        rule("X1", [("grau_saturacao", ">=", 0.5)], "a", 0.0),
        rule("X2", [], "b", 0.5),
    ]
    report = audit_rules(rules, {"a": [], "b": []})
    assert report.invalid_cf == ["X1"]
    assert report.empty_conditions == ["X2"]


def test_detecta_redundancia_e_contradicao():
    condition = ("grau_saturacao", ">=", 0.9)
    rules = [
        rule("A", [condition], "congestao", 0.8),
        rule("B", [condition], "congestao", 0.6),
        rule("C", [condition], "semaforo", 0.7),
    ]
    report = audit_rules(rules, {"congestao": [], "semaforo": []})
    assert report.redundant_rules == [("A", "B")]
    assert report.contradictions == [("A", "C"), ("B", "C")]


def test_detecta_medida_nunca_acionada():
    rules = [rule("A", [("grau_saturacao", ">=", 0.5)], "congestao", 0.8)]
    report = audit_rules(rules, {"congestao": [], "diagnostico_imaginario": []})
    assert report.unused_measures == ["diagnostico_imaginario"]


def test_detecta_conclusao_sem_medida():
    rules = [rule("A", [("grau_saturacao", ">=", 0.5)], "conclusao_solta", 0.8)]
    report = audit_rules(rules, {})
    assert report.conclusions_without_measures == ["conclusao_solta"]
    assert report.orphan_rules == ["A"]
