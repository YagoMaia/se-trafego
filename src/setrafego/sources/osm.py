"""Fatos observables de uma intersecao real obtidos do OpenStreetMap (Overpass).

A consulta retorna apenas atributos que de fato existem na fonte: classificacao
funcional da via, numero de faixas, velocidade regulamentada e presencia de
controlacao semaforica. Volumetria, fila, atraso e acidentes precisam de
levantamento de campo e ficam marcados como pendentes.
"""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from setrafego.domain.facts import ATTRIBUTES

DEFAULT_ENDPOINT = "https://overpass-api.de/api/interpreter"
USER_AGENT = "SE-TRAFEGO/0.1 (projeto academico de engenharia de trafego)"

QUERY_TEMPLATE = (
    "[out:json][timeout:20];"
    '(node["highway"="traffic_signal"](around:30,{lat},{lon});'
    'way["highway"="signalized"](around:30,{lat},{lon});'
    'way["highway"](around:60,{lat},{lon}););out body;'
)

FUNCIONAL_RANK = {
    "motorway": 5,
    "motorway_link": 4,
    "trunk": 4,
    "primary": 4,
    "secondary": 3,
    "tertiary": 2,
    "residential": 1,
    "unclassified": 1,
    "service": 0,
}
FUNCIONAL_TIPO = {5: "arterial", 4: "arterial", 3: "arterial", 2: "coletora"}


def build_query(lat: float, lon: float) -> str:
    """Montar a consulta Overpass para o entorno de uma intersecao."""
    return QUERY_TEMPLATE.format(lat=lat, lon=lon)


def _parse_speed(tag: str) -> float | None:
    """Extrair a velocidade regulamentada de tags como '50' ou '50 km/h'."""
    match = re.search(r"\d+", tag)
    return float(match.group()) if match else None


def _is_signalized(element: dict[str, Any]) -> bool:
    tags = element.get("tags", {})
    return tags.get("highway") == "traffic_signal" or tags.get("junction") in (
        "signalized",
        "signal",
    )


def parse_elements(elements: list[dict[str, Any]]) -> dict[str, Any]:
    """Converter elementos Overpass em fatos do dominio, quando disponiveis."""
    facts: dict[str, Any] = {}
    ways = [e for e in elements if e.get("type") == "way"]
    signals = [e for e in elements if _is_signalized(e)]

    if signals:
        facts["tem_semaforo"] = True

    ranked = []
    for way in ways:
        highway = way.get("tags", {}).get("highway", "")
        rank = FUNCIONAL_RANK.get(highway)
        if rank is not None:
            ranked.append((rank, way))
    if ranked:
        rank, critical_way = max(ranked, key=lambda item: item[0])
        facts["tipo_via"] = FUNCIONAL_TIPO.get(rank, "local")
        lanes = critical_way.get("tags", {}).get("lanes")
        if lanes:
            match = re.search(r"\d+", lanes)
            if match:
                facts["n_faixas"] = int(match.group())
        speed = critical_way.get("tags", {}).get("maxspeed")
        if speed:
            parsed = _parse_speed(speed)
            if parsed is not None:
                facts["velocidade_nominal_kmh"] = parsed

    return facts


def fetch_elements(
    lat: float, lon: float, endpoint: str = DEFAULT_ENDPOINT
) -> list[dict[str, Any]]:
    """Consultar o Overpass e devolver os elementos da intersecao."""
    url = f"{endpoint}?data={urllib.parse.quote(build_query(lat, lon))}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except Exception as exc:  # rede indisponivel ou servidor sobrecarregado
        raise RuntimeError(f"falha ao consultar Overpass: {exc}") from exc
    return payload.get("elements", [])


def pending_attributes(facts: dict[str, Any]) -> list[str]:
    """Listar os atributos que ainda precisam de levantamento de campo."""
    return [attr.name for attr in ATTRIBUTES.values() if attr.name not in facts]


def load_response(path: Path) -> list[dict[str, Any]]:
    """Carregar uma resposta Overpass salva em disco (modo offline)."""
    with path.open(encoding="utf-8") as handle:
        return json.load(handle).get("elements", [])
