"""Registro de atributos do dominio e validacao dos fatos de entrada.

A base de fatos de um sistema especialista precisa de um dicionario controlado:
cada atributo tem nome, tipo, unidade e restricao de valores. Isso evita que uma
regra seja avaliada contra um fato mal formado e permite a entrevista guiada.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

TRUE_WORDS = {"true", "sim", "y", "1"}
FALSE_WORDS = {"false", "nao", "n", "no", "0"}


@dataclass(frozen=True)
class Attribute:
    """Definicao de um atributo observavel de uma intersecao."""

    name: str
    label: str
    kind: str
    unidade: str = ""
    minimum: float | None = None
    maximum: float | None = None
    choices: tuple[str, ...] = ()
    obligatory: bool = True


ATTRIBUTES: dict[str, Attribute] = {
    "volume_veiculos_veh_h": Attribute(
        "volume_veiculos_veh_h",
        "Volume de veiculos na abordagem critica (veic/h)",
        "float",
        "veic/h",
        minimum=0,
    ),
    "capacidade_veh_h": Attribute(
        "capacidade_veh_h",
        "Capacidade da abordagem critica (veic/h)",
        "float",
        "veic/h",
        minimum=1,
    ),
    "n_fases": Attribute(
        "n_fases",
        "Numero de fases do semforo",
        "int",
        minimum=1,
        maximum=6,
    ),
    "tempo_perdas_s": Attribute(
        "tempo_perdas_s",
        "Tempo total de perdas por ciclo (s)",
        "float",
        "s",
        minimum=0,
    ),
    "ciclo_atual_s": Attribute(
        "ciclo_atual_s",
        "Tempo de ciclo em uso (s)",
        "float",
        "s",
        minimum=5,
    ),
    "verde_principal_s": Attribute(
        "verde_principal_s",
        "Tempo de verde da fase critica (s)",
        "float",
        "s",
        minimum=0,
    ),
    "desfase_s": Attribute(
        "desfase_s",
        "Desfase (offset) em relacao a intersecao de referencia (s)",
        "float",
        "s",
        minimum=0,
    ),
    "fila_max_m": Attribute(
        "fila_max_m",
        "Maior fila observada na abordagem critica (m)",
        "float",
        "m",
        minimum=0,
    ),
    "delay_medio_s": Attribute(
        "delay_medio_s",
        "Atraso medio por veiculo medido em campo (s)",
        "float",
        "s",
        minimum=0,
    ),
    "velocidade_nominal_kmh": Attribute(
        "velocidade_nominal_kmh",
        "Velocidade regulamentada/operacional (km/h)",
        "float",
        "km/h",
        minimum=0,
    ),
    "volume_pedestres_peds_h": Attribute(
        "volume_pedestres_peds_h",
        "Volume de pedestres na travessia critica (ped/h)",
        "float",
        "ped/h",
        minimum=0,
    ),
    "largura_travessia_m": Attribute(
        "largura_travessia_m",
        "Largura da travessia de pedestres (m)",
        "float",
        "m",
        minimum=1,
    ),
    "acidentes_5anos": Attribute(
        "acidentes_5anos",
        "Acidentes registrados nos ultimos 5 anos",
        "int",
        minimum=0,
    ),
    "acidentes_com_pedestre": Attribute(
        "acidentes_com_pedestre",
        "Acidentes com envolvimento de pedestres nos ultimos 5 anos",
        "int",
        minimum=0,
    ),
    "tipo_via": Attribute(
        "tipo_via",
        "Classificacao funcional da via",
        "str",
        choices=("arterial", "coletora", "local"),
    ),
    "zoneamento": Attribute(
        "zoneamento",
        "Zoneamento do entorno da intersecao",
        "str",
        choices=("residencial", "comercial", "misto", "industrial"),
    ),
    "equipamentos_sensibles": Attribute(
        "equipamentos_sensibles",
        "Ha escola, hospital ou equipamento sensivel em um raio de 300 m",
        "bool",
    ),
    "visibilidade_boa": Attribute(
        "visibilidade_boa",
        "Visibilidade entre abordagens adequada",
        "bool",
    ),
    "sinalizacao_adequada": Attribute(
        "sinalizacao_adequada",
        "Sinalizacao vertical e horizontal completa e legivel",
        "bool",
    ),
    "iluminacao_noturna": Attribute(
        "iluminacao_noturna",
        "Intersecao iluminada a noite",
        "bool",
    ),
    "n_faixas": Attribute(
        "n_faixas",
        "Numero de faixas de circulation na abordagem critica",
        "int",
        minimum=1,
        maximum=6,
    ),
    "tem_semaforo": Attribute(
        "tem_semaforo",
        "A intersecao possui controle semaforico",
        "bool",
    ),
}


def _coerce_bool(raw: Any, name: str) -> bool:
    """Converter valores textuais de sim/nao em booleano."""
    if isinstance(raw, bool):
        return raw
    if isinstance(raw, str):
        low = raw.strip().lower()
        if low in TRUE_WORDS:
            return True
        if low in FALSE_WORDS:
            return False
    raise ValueError(f"{name}: valor {raw!r} não é um booleano válido")


def _coerce_number(raw: Any, name: str, kind: str) -> float:
    """Converter um valor bruto em int ou float, com mensagem clara de erro."""
    converter = int if kind == "int" else float
    try:
        return converter(raw)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name}: valor {raw!r} não é numérico") from exc


def coerce_value(attr: Attribute, raw: Any) -> Any:
    """Converter um valor bruto (JSON, CSV ou CLI) para o tipo do atributo."""
    if attr.kind == "bool":
        return _coerce_bool(raw, attr.name)
    if attr.kind in ("int", "float"):
        return _coerce_number(raw, attr.name, attr.kind)

    value = str(raw).strip().lower()
    if attr.choices and value not in attr.choices:
        raise ValueError(f"{attr.name}: valor {value!r} fora de {attr.choices}")
    return value


def _check_range(attr: Attribute, value: Any) -> None:
    if attr.minimum is not None and value < attr.minimum:
        raise ValueError(f"{attr.name}: {value} abaixo do minimo {attr.minimum}")
    if attr.maximum is not None and value > attr.maximum:
        raise ValueError(f"{attr.name}: {value} acima do maximo {attr.maximum}")


def validate_facts(raw: dict[str, Any]) -> dict[str, Any]:
    """Validar e normalizar os fatos de entrada contra o dicionario do dominio."""
    facts: dict[str, Any] = {}
    for name, raw_value in raw.items():
        attr = ATTRIBUTES.get(name)
        if attr is None:
            raise ValueError(f"atributo desconhecido: {name}")
        value = coerce_value(attr, raw_value)
        _check_range(attr, value)
        facts[name] = value

    missing = [a.name for a in ATTRIBUTES.values() if a.obligatory and a.name not in facts]
    if missing:
        raise ValueError(f"fatos obrigatorios ausentes: {', '.join(sorted(missing))}")
    return facts


def missing_attributes(facts: dict[str, Any]) -> list[Attribute]:
    """Retornar os atributos ainda nao informados, na ordem da entrevista."""
    return [attr for attr in ATTRIBUTES.values() if attr.name not in facts]
