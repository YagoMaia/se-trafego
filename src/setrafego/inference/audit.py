"""Auditoria de consistencia da base de conhecimento.

Um sistema especialista só é confiável se a sua base de regras é verificável.
Esta auditoria procura os defeitos classicos de uma base de conhecimento:
regras duplicadas, contraditórias, inalcançáveis, condições sobre atributos
que não existem no domínio e conclusões que não geram nenhuma medida.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from setrafego.domain.calculos import DERIVED_INPUTS, DERIVED_NAMES
from setrafego.domain.facts import ATTRIBUTES
from setrafego.inference.knowledge import Measure, Rule, load_measures, load_rules

IDENTIFIER_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
DEFAULT_MEASURES_PATH = Path(__file__).resolve().parent.parent / "knowledge" / "measures.json"


def _condition_names(rule: Rule, known: set[str]) -> set[str]:
    """Collectar nomes de atributos referenciados por uma regra.

    Identificadores de expressoes aritmeticas so sao considerados referencias
    quando correspondem a um atributo do dominio; valores literais ("arterial")
    ficam de fora.
    """
    names: set[str] = set()
    for condition in rule.all_conditions + rule.any_conditions:
        names.add(condition.attribute)
        if condition.expression:
            names.update(
                word for word in IDENTIFIER_RE.findall(condition.expression) if word in known
            )
    return names


@dataclass
class AuditReport:
    """Resultado consolidado da auditoria da base de regras."""

    total_rules: int
    duplicate_ids: list[str] = field(default_factory=list)
    invalid_cf: list[str] = field(default_factory=list)
    empty_conditions: list[str] = field(default_factory=list)
    unknown_attributes: dict[str, list[str]] = field(default_factory=dict)
    redundant_rules: list[tuple[str, str]] = field(default_factory=list)
    contradictions: list[tuple[str, str]] = field(default_factory=list)
    conclusions_without_measures: list[str] = field(default_factory=list)
    unused_measures: list[str] = field(default_factory=list)
    unused_attributes: list[str] = field(default_factory=list)
    unused_derived: list[str] = field(default_factory=list)
    orphan_rules: list[str] = field(default_factory=list)
    max_chain_depth: int = 0

    @property
    def problem_count(self) -> int:
        """Total de problemas detectados, independentemente de gravidade."""
        return (
            len(self.duplicate_ids)
            + len(self.invalid_cf)
            + len(self.empty_conditions)
            + len(self.unknown_attributes)
            + len(self.redundant_rules)
            + len(self.contradictions)
            + len(self.conclusions_without_measures)
            + len(self.unused_measures)
            + len(self.unused_attributes)
            + len(self.orphan_rules)
        )

    @property
    def blocking_count(self) -> int:
        """Problemas que invalidam a base e precisam de correcao imediata."""
        return (
            len(self.duplicate_ids)
            + len(self.invalid_cf)
            + len(self.empty_conditions)
            + len(self.unknown_attributes)
            + len(self.redundant_rules)
            + len(self.contradictions)
            + len(self.conclusions_without_measures)
        )

    def render(self) -> str:
        """Formatar o relatorio de auditoria em texto."""
        lines = [
            "AUDITORIA DA BASE DE CONHECIMENTO",
            "=" * 62,
            f"Regras analisadas: {self.total_rules}",
            f"Problemas detectados: {self.problem_count}",
            "",
        ]
        sections = [
            ("IDs duplicados", self.duplicate_ids),
            ("CF fora do intervalo (0, 1]", self.invalid_cf),
            ("Regras sem condicao", self.empty_conditions),
            ("Contradições: mesma condição, conclusões distintas", self.contradictions),
            ("Regras redundantes", self.redundant_rules),
            (
                "Atributos referenciados que não existem no domínio",
                list(self.unknown_attributes),
            ),
            ("Conclusões sem medida associada", self.conclusions_without_measures),
            ("Medidas nunca acionadas", self.unused_measures),
            ("Atributos do domínio nunca usados", self.unused_attributes),
            ("Fatos derivados nunca usados por regras", self.unused_derived),
            ("Regras órfãs (nenhuma consequência prática)", self.orphan_rules),
        ]
        for title, items in sections:
            lines.append(f"{title}: {len(items)}")
            for item in items:
                if isinstance(item, tuple):
                    lines.append(f"  - {item[0]} x {item[1]}")
                else:
                    lines.append(f"  - {item}")
        lines.append("")
        lines.append(f"Profundidade maxima do encadeamento: {self.max_chain_depth}")
        return "\n".join(lines)


def audit_rules(rules: list[Rule], measures: dict[str, list[Measure]]) -> AuditReport:
    """Executar todas as verificacoes de consistencia sobre a base."""
    report = AuditReport(total_rules=len(rules))
    known = set(ATTRIBUTES) | set(DERIVED_NAMES)

    _check_identifiers(rules, report)
    used, antecedents = _check_references(rules, known, report)
    _check_signatures(rules, report)
    _check_coverage(rules, measures, used, antecedents, report)
    report.max_chain_depth = _chain_depth(rules)
    return report


def _check_identifiers(rules: list[Rule], report: AuditReport) -> None:
    """Verificar IDs duplicados, CF fora do intervalo e regras sem condicao."""
    seen: set[str] = set()
    for rule in rules:
        if rule.id in seen:
            report.duplicate_ids.append(rule.id)
        seen.add(rule.id)
        if not 0 < rule.cf <= 1:
            report.invalid_cf.append(rule.id)
        if not rule.all_conditions and not rule.any_conditions:
            report.empty_conditions.append(rule.id)


def _check_references(
    rules: list[Rule], known: set[str], report: AuditReport
) -> tuple[set[str], dict[str, set[str]]]:
    """Validar os nomes referenciados e mapear quais conclusoes alimentam outras."""
    conclusions = {rule.conclusion for rule in rules}
    used: set[str] = set()
    antecedents: dict[str, set[str]] = {}
    for rule in rules:
        names = _condition_names(rule, known)
        used.update(names)
        for name in names:
            if name not in known and name not in conclusions:
                report.unknown_attributes.setdefault(rule.id, []).append(name)
            if name in conclusions:
                antecedents.setdefault(name, set()).add(rule.id)
    return used, antecedents


def _check_signatures(rules: list[Rule], report: AuditReport) -> None:
    """Identificar regras redundantes e contraditorias pela mesma condicao."""
    signature: dict[tuple, list[str]] = {}
    conclusion_of = {rule.id: rule.conclusion for rule in rules}
    for rule in rules:
        signature.setdefault((rule.all_conditions, rule.any_conditions), []).append(rule.id)
    for ids in signature.values():
        for i, first in enumerate(ids):
            for second in ids[i + 1 :]:
                if conclusion_of[first] == conclusion_of[second]:
                    report.redundant_rules.append((first, second))
                else:
                    report.contradictions.append((first, second))


def _check_coverage(
    rules: list[Rule],
    measures: dict[str, list[Measure]],
    used: set[str],
    antecedents: dict[str, set[str]],
    report: AuditReport,
) -> None:
    """Verificar se cada conclusao gera medida e se o dominio esta coberto."""
    conclusions = {rule.conclusion for rule in rules}
    report.conclusions_without_measures = sorted(
        conclusion for conclusion in conclusions if conclusion not in measures
    )
    report.unused_measures = sorted(
        conclusion for conclusion in measures if conclusion not in conclusions
    )
    effective = _closure(used)
    report.unused_attributes = sorted(name for name in ATTRIBUTES if name not in effective)
    report.unused_derived = sorted(name for name in DERIVED_NAMES if name not in used)
    report.orphan_rules = [
        rule.id
        for rule in rules
        if rule.conclusion not in measures and rule.conclusion not in antecedents
    ]


def _closure(names: set[str]) -> set[str]:
    """Expandir nomes usados pelos fatos derivados ate seu fechamento.

    Um atributo coletado em campo e considerado usado mesmo quando so entra
    na inferencia atraves de um fato calculado (ex.: capacidade_veh_h entra
    pelo grau de saturacao).
    """
    effective = set(names)
    changed = True
    while changed:
        changed = False
        for derived, inputs in DERIVED_INPUTS.items():
            if derived in effective:
                for name in inputs:
                    if name not in effective:
                        effective.add(name)
                        changed = True
    return effective


def _chain_depth(rules: list[Rule]) -> int:
    """Calcular o comprimento maximo de uma cadeia de conclusoes encadeadas."""
    conclusions = {rule.conclusion for rule in rules}
    dependencies: dict[str, set[str]] = {}
    for rule in rules:
        premises = {c.attribute for c in rule.all_conditions + rule.any_conditions}
        dependencies[rule.conclusion] = {p for p in premises if p in conclusions}

    def depth(conclusion: str, trail: frozenset[str]) -> int:
        if conclusion in trail:
            return 0
        parents = dependencies.get(conclusion, set())
        return 1 + max((depth(parent, trail | {conclusion}) for parent in parents), default=0)

    return max((depth(rule.conclusion, frozenset()) for rule in rules), default=0)


def audit_files(rules_path: Path, measures_path: Path) -> AuditReport:
    """Carregar regras e medidas de arquivos e auditar."""
    return audit_rules(load_rules(rules_path), load_measures(measures_path))
