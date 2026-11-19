"""Representacao do conhecimento: regras de producao e frames de medidas.

Formato de uma regra (JSON):

    {
      "id": "R001",
      "assunto": "demanda",
      "quando": {"all": [{"atributo": "grau_saturacao", "operador": ">=", "valor": 0.9}]},
      "entao": {"conclusao": "congestao_critica", "cf": 0.85},
      "fonte": "HCM 6th ed., cap. 19 (LOS F)"
    }
"""

from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from setrafego.domain.calculos import DERIVED_NAMES
from setrafego.domain.facts import ATTRIBUTES, FALSE_WORDS, TRUE_WORDS

OPERATORS = ("==", "!=", ">=", "<=", ">", "<", "in", "not in")
CONTEXT_NAMES = set(ATTRIBUTES) | set(DERIVED_NAMES)

CONDITION_RE = re.compile(
    r"^\s*([a-z_][a-z0-9_]*)\s+(" + "|".join(re.escape(op) for op in OPERATORS) + r")\s+(.+?)\s*$"
)

# Expressao aritmetica simples permitidas no lado direito de uma condicao,
# como "ciclo_webster_s - 10". A validacao por regex impede qualquer outro codigo.
SAFE_EXPRESSION_RE = re.compile(r"^[A-Za-z0-9_]+\s*([-+*/]\s*[A-Za-z0-9_()]+\s*)*$")


def _normalize(value: Any) -> Any:
    """Normalizar textos para comparacoes entre maiusculas e minusculas."""
    return value.lower() if isinstance(value, str) else value


def _as_value(value: Any) -> Any:
    """Guardar listas como tuplas para que as condicoes continuem hashables."""
    return tuple(value) if isinstance(value, list) else value


def eval_expression(expression: str, context: dict[str, Any]) -> Any:
    """Avaliar uma expressao aritmetica usando apenas fatos numericos do contexto.

    Se a expressao for um identificador sozinho que nao existe entre os fatos
    numericos (ex.: `arterial`), ele e tratado como literal textual, o que
    permite comparacoes como `tipo_via == arterial`.
    """
    if not SAFE_EXPRESSION_RE.match(expression):
        raise ValueError(f"expressao nao permitida: {expression!r}")
    variables = {
        key: value
        for key, value in context.items()
        if isinstance(value, (int, float)) and not isinstance(value, bool)
    }
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", expression) and expression not in variables:
        return expression.strip().lower()
    try:
        return float(eval(expression, {"__builtins__": {}}, variables))
    except NameError as exc:
        raise ValueError(f"expressao usa atributo inexistente: {expression!r}") from exc


@dataclass(frozen=True)
class Condition:
    """Uma condicao atomica sobre um fato ou sobre uma conclusao previa."""

    attribute: str
    operator: str
    value: Any = None
    expression: str | None = None

    def resolved_value(self, context: dict[str, Any]) -> Any:
        """Valor esperado pela condicao: literal ou expressao calculada."""
        if self.expression is None:
            return self.value
        return eval_expression(self.expression, context)

    def evaluate(self, context: dict[str, Any]) -> bool:
        """Verificar se a condicao se sustenta no contexto atual de trabalho."""
        if self.attribute not in context:
            return False
        actual = context[self.attribute]
        target = self.resolved_value(context)
        if self.operator == "in":
            return _normalize(actual) in [_normalize(v) for v in target]
        if self.operator == "not in":
            return _normalize(actual) not in [_normalize(v) for v in target]
        if self.operator == "==":
            return _normalize(actual) == _normalize(target)
        if self.operator == "!=":
            return _normalize(actual) != _normalize(target)
        if actual is None:
            return False
        if self.operator == ">=":
            return actual >= target
        if self.operator == "<=":
            return actual <= target
        if self.operator == ">":
            return actual > target
        return actual < target


@dataclass(frozen=True)
class Rule:
    """Regra de producao: quando (AND de condicoes) -> conclusao com CF."""

    id: str
    assunto: str
    all_conditions: tuple[Condition, ...]
    any_conditions: tuple[Condition, ...]
    conclusion: str
    cf: float
    fonte: str = ""

    def applicable(self, context: dict[str, Any]) -> bool:
        """Uma regra e aplicável se todas as condicoes AND e ao menos uma ANY."""
        if not all(c.evaluate(context) for c in self.all_conditions):
            return False
        if self.any_conditions and not any(c.evaluate(context) for c in self.any_conditions):
            return False
        return True


@dataclass
class Measure:
    """Frame de uma medida de engenharia de trafego (custo, prazo, eficacia)."""

    name: str
    custo: str
    prazo: str
    eficacia: float
    observacao: str = ""


def parse_value(raw: str) -> Any:
    """Converter o valor textual de uma condicao em bool, float ou string."""
    low = raw.strip().lower()
    if low in ("true", "sim"):
        return True
    if low in ("false", "nao"):
        return False
    try:
        return float(raw)
    except ValueError:
        return low


def parse_condition(text: str) -> Condition:
    """Parsear 'atributo operador valor' em uma Condition.

    Valores com operadores aritmeticos (ex.: `ciclo_webster_s - 10`) viram uma
    expressao avaliada contra os fatos do contexto; demais valores viram
    literal numerico, booleano ou textual.
    """
    match = CONDITION_RE.match(text)
    if not match:
        raise ValueError(f"condicao invalida: {text!r}")
    attribute, operator, raw_value = match.groups()

    if operator in ("in", "not in"):
        value = tuple(parse_value(item) for item in raw_value.split("|"))
        return Condition(attribute, operator, value)

    low = raw_value.strip().lower()
    if re.fullmatch(r"[a-z]+", low) and (low in TRUE_WORDS or low in FALSE_WORDS):
        return Condition(attribute, operator, low in TRUE_WORDS)

    if low in CONTEXT_NAMES or (
        re.search(r"[-+*/()]", raw_value) and SAFE_EXPRESSION_RE.match(raw_value)
    ):
        return Condition(attribute, operator, expression=raw_value)
    return Condition(attribute, operator, parse_value(raw_value))


def condition_from_dict(data: dict[str, Any]) -> Condition:
    """Montar uma Condition a partir do objeto JSON {atributo, operador, valor}."""
    return Condition(
        data["atributo"],
        data["operador"],
        _as_value(data.get("valor")),
        data.get("valor_expressao"),
    )


def rule_from_dict(data: dict[str, object]) -> Rule:
    """Montar uma Rule a partir do dicionario carregado do JSON.

    Aceita condicoes tanto como objeto (`{"atributo": ..., "operador": ...}`)
    quanto como texto (`"grau_saturacao >= 0.9"`), o que facilita editar a base
    a mao sem perder legibilidade.
    """
    when = data.get("quando", {})

    def build(item: object) -> Condition:
        if isinstance(item, dict):
            return condition_from_dict(item)
        return parse_condition(str(item))

    return Rule(
        id=data["id"],
        assunto=data.get("assunto", "geral"),
        all_conditions=tuple(build(c) for c in when.get("all", [])),
        any_conditions=tuple(build(c) for c in when.get("any", [])),
        conclusion=data["entao"]["conclusao"],
        cf=float(data["entao"]["cf"]),
        fonte=data.get("fonte", ""),
    )


def rule_from_csv_row(row: dict[str, str]) -> Rule:
    """Montar uma Rule a partir de uma linha da planilha do especialista."""
    conditions = [c.strip() for c in row["condicoes"].split(";") if c.strip()]
    any_text = row.get("qualquer", "")
    return Rule(
        id=row["id"].strip(),
        assunto=row["assunto"].strip(),
        all_conditions=tuple(parse_condition(c) for c in conditions),
        any_conditions=tuple(parse_condition(c) for c in any_text.split(";") if c.strip()),
        conclusion=row["conclusao"].strip(),
        cf=float(row["cf"]),
        fonte=row.get("fonte", "").strip(),
    )


def load_rules(path: Path) -> list[Rule]:
    """Carregar a base de conhecimento de um arquivo JSON ou CSV."""
    if path.suffix == ".csv":
        with path.open(encoding="utf-8", newline="") as handle:
            return [rule_from_csv_row(row) for row in csv.DictReader(handle)]
    with path.open(encoding="utf-8") as handle:
        return [rule_from_dict(item) for item in json.load(handle)]


def load_measures(path: Path) -> dict[str, list[Measure]]:
    """Carregar os frames de medidas indexados pelo diagnostico."""
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle)
    return {
        diagnosis: [Measure(**item) for item in measures] for diagnosis, measures in data.items()
    }


def rule_to_dict(rule: Rule) -> dict[str, Any]:
    """Serializar uma regra para JSON, preservando expressoes aritmeticas."""

    def dump(condition: Condition) -> dict[str, Any]:
        if condition.expression is not None:
            return {
                "atributo": condition.attribute,
                "operador": condition.operator,
                "valor_expressao": condition.expression,
            }
        return {
            "atributo": condition.attribute,
            "operador": condition.operator,
            "valor": condition.value,
        }

    return {
        "id": rule.id,
        "assunto": rule.assunto,
        "quando": {
            "all": [dump(c) for c in rule.all_conditions],
            "any": [dump(c) for c in rule.any_conditions],
        },
        "entao": {"conclusao": rule.conclusion, "cf": rule.cf},
        "fonte": rule.fonte,
    }


DEFAULT_RULES = Path(__file__).resolve().parent.parent / "knowledge" / "rules.json"
DEFAULT_MEASURES = Path(__file__).resolve().parent.parent / "knowledge" / "measures.json"
DEFAULT_RULES_CSV = Path("data/regras_experto.csv")


def find_conflicting_rules(rules: list[Rule]) -> list[tuple[str, str]]:
    """Detectar pares de regras identicas que concluem coisas opostas."""
    by_id = {rule.id: rule for rule in rules}
    conflicts: list[tuple[str, str]] = []
    for i, first in enumerate(rules):
        for second in rules[i + 1 :]:
            same_conditions = first.all_conditions == second.all_conditions
            if same_conditions and first.conclusion != second.conclusion:
                conflicts.append((first.id, second.id))
    return [pair for pair in conflicts if pair[0] in by_id and pair[1] in by_id]
