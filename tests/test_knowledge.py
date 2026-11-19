"""Testes da representacao e ingestao do conhecimento."""

from __future__ import annotations

from pathlib import Path

import pytest

from setrafego.inference.knowledge import find_conflicting_rules, load_rules
from setrafego.ingestao import ingest

REGRAS_CSV = Path("data/regras_experto.csv")


def test_parse_condicao_booleana():
    condition = _parse("sinalizacao_adequada == nao")
    assert condition.operator == "=="
    assert condition.value is False


def test_parse_condicao_lista():
    condition = _parse("tipo_via in arterial|coletora")
    assert condition.value == ("arterial", "coletora")


def test_parse_condicao_numerica():
    condition = _parse("grau_saturacao >= 0.90")
    assert condition.attribute == "grau_saturacao"
    assert condition.value == 0.90


def test_condicao_invalida():
    with pytest.raises(ValueError):
        _parse("grau_saturacao 0.90")


def test_zero_nao_e_confundido_com_booleano():
    condition = _parse("desfase_s == 0")
    assert condition.value == 0.0
    assert not isinstance(condition.value, bool)


def test_condicao_com_expressao():
    condition = _parse("ciclo_atual_s < ciclo_webster_s - 10")
    assert condition.expression == "ciclo_webster_s - 10"
    assert condition.evaluate({"ciclo_atual_s": 90, "ciclo_webster_s": 180})
    assert not condition.evaluate({"ciclo_atual_s": 175, "ciclo_webster_s": 180})


def test_comparacao_de_texto_ignora_maieusculas():
    condition = _parse("los_semaforica in D|E|F")
    assert condition.evaluate({"los_semaforica": "F"})
    assert not condition.evaluate({"los_semaforica": "A"})


def _parse(text: str):
    from setrafego.inference.knowledge import parse_condition

    return parse_condition(text)


def test_base_embarcada_tem_regras_suficientes():
    rules = load_rules(REGRAS_CSV)
    assert len(rules) >= 35


def test_base_embarcada_consistente():
    rules = load_rules(REGRAS_CSV)
    assert find_conflicting_rules(rules) == []
    assert all(rule.cf > 0 for rule in rules)
    ids = {rule.id for rule in rules}
    assert len(ids) == len(rules)


def test_ingestao_produz_json_carregavel(tmp_path):
    out = tmp_path / "rules.json"
    total = ingest(REGRAS_CSV, out)
    loaded = load_rules(out)
    assert total == len(loaded)
    assert loaded[0].id == "R001"
