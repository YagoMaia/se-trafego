"""Testes dos calculos de dominio (fatos derivados)."""

from __future__ import annotations

import pytest

from setrafego.domain.calculos import (
    ciclo_webster_s,
    derive_facts,
    grau_saturacao,
    nivel_servicio,
    verde_pedestre_necessario_s,
)
from setrafego.domain.facts import validate_facts


def test_grau_saturacao():
    assert grau_saturacao(1900, 1800) == pytest.approx(1.0556, abs=1e-3)
    assert grau_saturacao(100, 0) == 0.0


def test_ciclo_webster_diverge_proximo_da_capacidade():
    """Webster cresce sem limite perto de v/c = 1; o teto pratico e 180 s."""
    assert ciclo_webster_s(12, 4, 0.95) == 180.0
    assert ciclo_webster_s(10, 3, 0.5) == pytest.approx((30 + 4) / 0.5)


def test_verde_pedestre():
    assert verde_pedestre_necessario_s(22) == pytest.approx(21.33, abs=0.01)


def test_nivel_servicio():
    assert nivel_servicio(8) == "A"
    assert nivel_servicio(95) == "F"


def test_fatos_derivados(base_facts):
    facts = validate_facts(base_facts)
    derived = derive_facts(facts)
    assert derived["grau_saturacao"] == pytest.approx(0.833, abs=1e-3)
    assert derived["los_semaforica"] == "C"
    assert derived["deficit_verde_pedestre_s"] == 0.0
    assert derived["participacao_pedestre_acidentes"] == pytest.approx(0.333, abs=1e-3)
