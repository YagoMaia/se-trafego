"""Testes da entrevista guiada."""

from __future__ import annotations

from setrafego.domain.facts import ATTRIBUTES
from setrafego.inference.knowledge import DEFAULT_RULES, load_rules
from setrafego.ui.interview import attributes_for


def test_entrevista_coleta_todos_os_atributos():
    rules = load_rules(DEFAULT_RULES)
    asked = attributes_for(rules, "pedestre")
    assert len(asked) == len(ATTRIBUTES)


def test_entrevista_prioriza_o_assunto_escolhido():
    rules = load_rules(DEFAULT_RULES)
    names = [attr.name for attr in attributes_for(rules, "pedestre")]
    assert names.index("volume_pedestres_peds_h") < names.index("tempo_perdas_s")
    assert names.index("largura_travessia_m") < names.index("n_faixas")
