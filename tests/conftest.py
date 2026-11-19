"""Fixture com fatos completos para os testes unitarios."""

from __future__ import annotations

import pytest

BASE_FACTS = {
    "volume_veiculos_veh_h": 1000,
    "capacidade_veh_h": 1200,
    "n_fases": 3,
    "tempo_perdas_s": 10,
    "ciclo_atual_s": 80,
    "verde_principal_s": 25,
    "desfase_s": 0,
    "fila_max_m": 50,
    "delay_medio_s": 30,
    "velocidade_nominal_kmh": 50,
    "volume_pedestres_peds_h": 50,
    "largura_travessia_m": 12,
    "acidentes_5anos": 3,
    "acidentes_com_pedestre": 1,
    "tipo_via": "arterial",
    "zoneamento": "misto",
    "equipamentos_sensibles": False,
    "visibilidade_boa": True,
    "sinalizacao_adequada": True,
    "iluminacao_noturna": True,
    "n_faixas": 2,
    "tem_semaforo": True,
}


@pytest.fixture
def base_facts() -> dict:
    """Copiar os fatos base para permitir modificacoes por teste."""
    return dict(BASE_FACTS)
