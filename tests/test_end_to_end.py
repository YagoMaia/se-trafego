"""Testes de ponta a ponta: base embarcada + casos de validacao."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from setrafego.inference.engine import InferenceEngine
from setrafego.inference.explain import explain
from setrafego.inference.knowledge import DEFAULT_MEASURES, DEFAULT_RULES, load_measures, load_rules
from setrafego.ui.report import render_report

CASOS = sorted(Path("data/casos").glob("*.json"))


@pytest.fixture(scope="module")
def engine() -> InferenceEngine:
    """Motor construido com a base de conhecimento embarcada."""
    return InferenceEngine(load_rules(DEFAULT_RULES), load_measures(DEFAULT_MEASURES))


def test_fato_obrigatorio_faltante():
    rules = load_rules(DEFAULT_RULES)
    engine = InferenceEngine(rules, load_measures(DEFAULT_MEASURES))
    with Path("data/casos/caso_01.json").open(encoding="utf-8") as handle:
        facts = json.load(handle)["fatos"]
    incomplete = {k: v for k, v in facts.items() if k != "volume_veiculos_veh_h"}
    with pytest.raises(ValueError):
        engine.run(incomplete)


@pytest.mark.parametrize("case_path", CASOS)
def test_casos_recuperam_diagnosticos_esperados(engine, case_path):
    with case_path.open(encoding="utf-8") as handle:
        payload = json.load(handle)
    result = engine.run(payload["fatos"])
    adopted = {d.conclusion for d in result.diagnoses if d.cf >= 0.5}
    missing = set(payload["diagnosticos_esperados"]) - adopted
    assert not missing, f"{case_path.name} nao recuperou: {missing}"


def test_relatorio_e_explicacao(engine):
    with Path("data/casos/caso_01.json").open(encoding="utf-8") as handle:
        payload = json.load(handle)
    result = engine.run(payload["fatos"])
    report = render_report(result, show_explanation=True)
    assert "SE-TRAFEGO" in report
    assert "Recomendacoes" in report
    assert "[R001]" in report
    assert result.recommendations


def test_conclusoes_intermediarias_aparecem(engine):
    """Um diagnostico derivado de outro prova o encadeamento para frente."""
    with Path("data/casos/caso_03.json").open(encoding="utf-8") as handle:
        payload = json.load(handle)
    result = engine.run(payload["fatos"])
    firing = next(f for f in result.firings if f.rule_id == "R022")
    assert firing.antecedent_cf < 1.0
    assert "conflito_pedestre_agudo" in [attr for attr, _value, _cf in firing.premises]


def test_explicacao_establece_cadena(engine):
    with Path("data/casos/caso_03.json").open(encoding="utf-8") as handle:
        payload = json.load(handle)
    result = engine.run(payload["fatos"])
    lines = explain(result, "prioridade_pedestre_alta")
    assert any("como 'conflito_pedestre_agudo'" in line for line in lines)
