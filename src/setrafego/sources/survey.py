"""Ingestao de fatos obtidos por levantamento de campo.

Formato esperado do CSV:

    atributo,valor,fonte
    volume_veiculos_veh_h,1850,"Contagem manual, 17/09/2026, 18h-19h"

Cada linha carrega a proveniencia do dado, o que permite ao relatorio final
informar quais fatos sao medidos e quais sao estimados.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from setrafego.domain.facts import ATTRIBUTES, coerce_value


def read_survey(path: Path) -> tuple[dict[str, Any], dict[str, str]]:
    """Ler a planilha de campo e retornar (fatos, fonte_por_attributo)."""
    facts: dict[str, Any] = {}
    sources: dict[str, str] = {}
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            name = row["atributo"].strip().lower()
            if name not in ATTRIBUTES:
                raise ValueError(f"atributo desconhecido no levantamento: {name}")
            facts[name] = coerce_value(ATTRIBUTES[name], row["valor"])
            sources[name] = (row.get("fonte") or "").strip()
    return facts, sources


def write_case(
    name: str,
    facts: dict[str, Any],
    sources: dict[str, str],
    output: Path,
    pending: list[str] | None = None,
) -> Path:
    """Escrever um caso no formato consumido pelo comando diagnostico."""
    payload = {
        "nome": name,
        "fatos": facts,
        "fontes": sources,
        "pendentes": pending or [],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
    return output


def merge_with_base(base: Path, facts: dict[str, Any], sources: dict[str, str]) -> dict[str, Any]:
    """Combinar os fatos de uma base existente (ex.: importada do OSM) com a planilha."""
    with base.open(encoding="utf-8") as handle:
        payload = json.load(handle)
    merged = {**payload.get("fatos", {}), **facts}
    merged_sources = {**payload.get("fontes", {}), **sources}
    return {"nome": payload.get("nome", base.stem), "fatos": merged, "fontes": merged_sources}
