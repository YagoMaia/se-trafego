"""Entrevista guiada: o sistema pergunta apenas o que as regras precisam saber."""

from __future__ import annotations

import re
from typing import Any

from setrafego.domain.facts import ATTRIBUTES, Attribute
from setrafego.inference.knowledge import Rule

ASSUNTOS = ("demanda", "timing", "pedestre", "seguranca", "geometria")
IDENTIFIER_RE = re.compile(r"[a-z_][a-z0-9_]*")


def attributes_for(rules: list[Rule], assunto: str | None = None) -> list[Attribute]:
    """Ordenar os atributos a perguntar: primeiro os do assunto, depois o resto.

    A entrevista sempre coleta o conjunto completo de fatos (a validacao exige
    todos), mas a ordem segue as regras do assunto escolhido, o que torna a
    conversa com o engenheiro mais curta e mais pertinente.
    """
    needed: set[str] = set()
    for rule in rules:
        if assunto and rule.assunto != assunto:
            continue
        for condition in rule.all_conditions + rule.any_conditions:
            needed.add(condition.attribute)
            if condition.expression:
                needed.update(IDENTIFIER_RE.findall(condition.expression))

    relevant = [attr for attr in ATTRIBUTES.values() if attr.name in needed]
    rest = [attr for attr in ATTRIBUTES.values() if attr.name not in needed]
    return relevant + rest


def _prompt(attr: Attribute) -> Any:
    hint = f" [{attr.unidade}]" if attr.unidade else ""
    if attr.choices:
        hint = f" {'|'.join(attr.choices)}"
    while True:
        try:
            raw = input(f"{attr.label}{hint}: ").strip()
        except EOFError as exc:
            raise ValueError(f"entrevista interrompida antes de responder {attr.name}") from exc
        if not raw:
            print("  valor obrigatorio, tente novamente.")
            continue
        try:
            if attr.kind == "bool":
                return raw.lower() in ("sim", "s", "true", "1")
            if attr.kind == "int":
                return int(raw)
            if attr.kind == "float":
                return float(raw)
            return raw
        except ValueError:
            print("  valor invalido, tente novamente.")


def collect_facts(rules: list[Rule], assunto: str | None = None) -> dict[str, Any]:
    """Coletar os fatos do usuario por meio de uma entrevista sequencial."""
    print(f"\nEntrevista (foco: {assunto or 'todos os assuntos'})")
    print("Responda com os valores observados em campo.\n")
    facts: dict[str, Any] = {}
    for attr in attributes_for(rules, assunto):
        facts[attr.name] = _prompt(attr)
    return facts
