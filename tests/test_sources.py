"""Testes dos adaptadores de fontes externas de fatos."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from setrafego.sources.osm import (
    parse_elements,
    pending_attributes,
)
from setrafego.sources.survey import merge_with_base, read_survey, write_case

FIXTURE = Path("data/fixtures/osm_intersecao.json")
SURVEY = Path("data/levantamento_campo.csv")


def test_parse_elements_extrai_geometria():
    with FIXTURE.open(encoding="utf-8") as handle:
        elements = json.load(handle)["elements"]
    facts = parse_elements(elements)
    assert facts["tem_semaforo"] is True
    assert facts["tipo_via"] == "arterial"
    assert facts["n_faixas"] == 3
    assert facts["velocidade_nominal_kmh"] == 50.0


def test_parse_elements_sem_elementos():
    assert parse_elements([]) == {}


def test_pending_attributes_sao_os_que_faltam():
    facts = parse_elements(json.loads(FIXTURE.read_text(encoding="utf-8"))["elements"])
    pending = pending_attributes(facts)
    assert "volume_veiculos_veh_h" in pending
    assert "n_faixas" not in pending
    assert len(pending) == 22 - len(facts)


def test_levantamento_valida_tipos():
    facts, sources = read_survey(SURVEY)
    assert facts["equipamentos_sensibles"] is True
    assert facts["acidentes_5anos"] == 11
    assert isinstance(facts["zoneamento"], str)
    assert sources["volume_veiculos_veh_h"].startswith("Contagem")


def test_levantamento_rejeita_attributo_desconhecido(tmp_path):
    bad = tmp_path / "ruim.csv"
    bad.write_text("atributo,valor,fonte\nfoo,1,bar\n", encoding="utf-8")
    with pytest.raises(ValueError):
        read_survey(bad)


def test_mescla_osm_e_campo_produz_caso_completo(tmp_path):
    osm_facts = parse_elements(json.loads(FIXTURE.read_text(encoding="utf-8"))["elements"])
    base = tmp_path / "draft.json"
    write_case(
        "Intersecao teste",
        osm_facts,
        {name: "OpenStreetMap (Overpass)" for name in osm_facts},
        base,
        pending_attributes(osm_facts),
    )
    survey_facts, survey_sources = read_survey(SURVEY)
    merged = merge_with_base(base, survey_facts, survey_sources)
    assert merged["fatos"]["n_faixas"] == 3
    assert merged["fatos"]["volume_veiculos_veh_h"] == 1850
    assert "OpenStreetMap" in merged["fontes"]["tipo_via"]
    assert not merged["fatos"].get("pendentes")
