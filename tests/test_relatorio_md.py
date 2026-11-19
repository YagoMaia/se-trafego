"""Testes do relatorio Markdown."""

from __future__ import annotations

import json
from pathlib import Path

from setrafego.domain.facts import validate_facts
from setrafego.inference.engine import InferenceEngine
from setrafego.inference.knowledge import (
    DEFAULT_MEASURES,
    DEFAULT_RULES,
    load_measures,
    load_rules,
)
from setrafego.ui.relatorio_md import render_markdown, write_markdown

CASE = Path("data/casos/caso_01.json")


def build_result():
    """Executar o motor sobre o caso 01 para alimentar o relatorio."""
    engine = InferenceEngine(load_rules(DEFAULT_RULES), load_measures(DEFAULT_MEASURES))
    with CASE.open(encoding="utf-8") as handle:
        payload = json.load(handle)
    return engine.run(validate_facts(payload["fatos"])), payload


def test_relatorio_contiene_secciones_clave():
    result, payload = build_result()
    text = render_markdown(result, payload["nome"], payload.get("fontes"))
    for section in (
        "# SE-TRAFEGO",
        "## 1. Resumo executivo",
        "## 2. Fatos de entrada",
        "## 3. Fatos derivados",
        "## 4. Diagnósticos",
        "## 5. Recomendações priorizadas",
        "## 6. Cadeia de raciocínio",
        "## 7. Métricas da inferência",
    ):
        assert section in text
    assert "congestao_critica" in text
    assert "| R001 |" in text


def test_relatorio_indica_a_origem_de_cada_medida():
    result, payload = build_result()
    text = render_markdown(result, payload["nome"], payload.get("fontes"))
    assert "| congestao_critica |" in text


def test_relatorio_escrito(tmp_path):
    result, payload = build_result()
    out = write_markdown(result, payload["nome"], tmp_path / "rel.md")
    assert out.read_text(encoding="utf-8").startswith("# SE-TRAFEGO")
