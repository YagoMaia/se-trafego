"""Testes do tratamento de incerteza (fator de certeza estilo MYCIN)."""

from __future__ import annotations

import pytest

from setrafego.inference.certainty import (
    combine_cf,
    confidence_label,
    is_relevant,
    propagate_cf,
)


def test_combina_cf_positivos():
    """CF 0.85 e 0.50 na mesma conclusao resultam em 0.925."""
    assert combine_cf(0.85, 0.50) == pytest.approx(0.925)


def test_combina_cf_opostos():
    """Evidencia contraria reduz a confianca, nunca a anula por completo."""
    assert combine_cf(0.80, -0.60) == pytest.approx(0.50)


def test_combina_cf_negativos_limitado_a_minus_um():
    """Dos CF negativos nao podem ultrapassar o limite do intervalo."""
    assert combine_cf(-0.50, -0.50) == pytest.approx(-1.0)


def test_propagacao_multiplica_pela_confianca_do_antecedente():
    assert propagate_cf(0.85, 0.50) == pytest.approx(0.425)


def test_limiar_de_relevancia():
    assert is_relevant(0.20)
    assert not is_relevant(0.19)
    assert is_relevant(-0.30)


def test_rotulo_qualitativo():
    assert confidence_label(0.9) == "muito provável"
    assert confidence_label(0.3) == "baixa confiança"
