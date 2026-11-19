"""Motor de inferencia: encadeamento para frente com fatores de certeza.

Ciclo classico de um sistema especialista:
    1. RECONHECER  -> encontrar regras aplicaveis ao contexto
    2. RESOLVER    -> combinar as contribuicoes quando mais de uma regra dispara
    3. ATUAR       -> inserir a nova crenca no contexto e recomecar o ciclo
O loop termina quando nenhuma regra nova dispara (ponto fixo).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from setrafego.domain.calculos import derive_facts
from setrafego.domain.facts import validate_facts
from setrafego.inference.certainty import (
    combine_cf,
    confidence_label,
    is_relevant,
    propagate_cf,
)
from setrafego.inference.knowledge import Condition, Measure, Rule


@dataclass
class Firing:
    """Registro de uma regra disparada, usado para a explicacao 'por que'."""

    rule_id: str
    assunto: str
    conclusion: str
    rule_cf: float
    antecedent_cf: float
    contributed_cf: float
    cf_before: float
    cf_after: float
    premises: list[tuple[str, Any, float]]
    iteration: int
    fonte: str = ""


@dataclass
class Diagnosis:
    """Conclusao adotada pelo sistema, com confianca e regras de origem."""

    conclusion: str
    cf: float
    rules: list[str] = field(default_factory=list)
    confidence_label: str = ""


@dataclass
class Recommendation:
    """Medida prescritiva ordenada por prioridade."""

    name: str
    custo: str
    prazo: str
    eficacia: float
    observacao: str
    diagnosis: str
    score: float
    priority: str


@dataclass
class Result:
    """Resultado completo de uma consulta ao sistema."""

    facts: dict[str, Any]
    derived: dict[str, Any]
    beliefs: dict[str, float]
    firings: list[Firing]
    diagnoses: list[Diagnosis]
    recommendations: list[Recommendation]
    iterations: int


class InferenceEngine:
    """Encadeamento para frente sobre regras de producao com fator de certeza."""

    def __init__(
        self,
        rules: list[Rule],
        measures: dict[str, list[Measure]],
        max_iterations: int = 20,
    ) -> None:
        """Armazenar a base de regras, os frames de medidas e o limite de ciclos."""
        self.rules = rules
        self.measures = measures
        self.max_iterations = max_iterations

    @staticmethod
    def _condition_confidence(
        condition: Condition,
        context: dict[str, Any],
        beliefs: dict[str, float],
    ) -> float:
        """Fatos observados tem certeza 1; conclusao intermediaria tem seu CF."""
        if condition.attribute in beliefs:
            return abs(beliefs[condition.attribute])
        return 1.0

    def _antecedent_confidence(
        self, rule: Rule, context: dict[str, Any], beliefs: dict[str, float]
    ) -> tuple[float, list[tuple[str, Any, float]]]:
        """Confianca dos antecedentes: min para AND, max para o grupo ANY."""
        premises: list[tuple[str, Any, float]] = []
        and_cf = 1.0
        for condition in rule.all_conditions:
            cf = self._condition_confidence(condition, context, beliefs)
            and_cf = min(and_cf, cf)
            premises.append((condition.attribute, context[condition.attribute], cf))

        if rule.any_conditions:
            any_cf = max(
                self._condition_confidence(c, context, beliefs) for c in rule.any_conditions
            )
            and_cf = min(and_cf, any_cf)
            for condition in rule.any_conditions:
                if condition.evaluate(context):
                    premises.append((condition.attribute, context[condition.attribute], any_cf))
        return and_cf, premises

    def run(self, raw_facts: dict[str, Any], top_measures: int = 12) -> Result:
        """Executar o ciclo de inferencia sobre um conjunto de fatos brutos."""
        facts = validate_facts(raw_facts)
        derived = derive_facts(facts)
        context: dict[str, Any] = {**facts, **derived}
        beliefs: dict[str, float] = {}
        firings: list[Firing] = []
        fired: set[str] = set()

        iterations = 0
        for iteration in range(1, self.max_iterations + 1):
            iterations = iteration
            changed = False
            for rule in self.rules:
                if rule.id in fired or not rule.applicable(context):
                    continue
                antecedent_cf, premises = self._antecedent_confidence(rule, context, beliefs)
                contributed = propagate_cf(rule.cf, antecedent_cf)
                if not is_relevant(contributed):
                    continue
                before = beliefs.get(rule.conclusion, 0.0)
                after = combine_cf(before, contributed)
                if after == before:
                    continue
                beliefs[rule.conclusion] = after
                context[rule.conclusion] = after
                fired.add(rule.id)
                changed = True
                firings.append(
                    Firing(
                        rule_id=rule.id,
                        assunto=rule.assunto,
                        conclusion=rule.conclusion,
                        rule_cf=rule.cf,
                        antecedent_cf=antecedent_cf,
                        contributed_cf=contributed,
                        cf_before=before,
                        cf_after=after,
                        premises=premises,
                        iteration=iteration,
                        fonte=rule.fonte,
                    )
                )
            if not changed:
                break

        diagnoses = self._diagnoses(beliefs, firings)
        return Result(
            facts=facts,
            derived=derived,
            beliefs=beliefs,
            firings=firings,
            diagnoses=diagnoses,
            recommendations=self._recommendations(diagnoses, top_measures),
            iterations=iterations,
        )

    @staticmethod
    def _diagnoses(beliefs: dict[str, float], firings: list[Firing]) -> list[Diagnosis]:
        """Ordenar as crencas por confianca e registrar as regras que contribuiam."""
        rules_by_conclusion: dict[str, list[str]] = {}
        for firing in firings:
            rules_by_conclusion.setdefault(firing.conclusion, []).append(firing.rule_id)
        return [
            Diagnosis(
                conclusion=conclusion,
                cf=cf,
                rules=rules_by_conclusion.get(conclusion, []),
                confidence_label=confidence_label(cf),
            )
            for conclusion, cf in sorted(beliefs.items(), key=lambda item: -item[1])
        ]

    def _recommendations(self, diagnoses: list[Diagnosis], top: int = 12) -> list[Recommendation]:
        """Transformar diagnostico em medidas, ordenadas por score de prioridade."""
        best: dict[str, Recommendation] = {}
        for diagnosis in diagnoses:
            for measure in self.measures.get(diagnosis.conclusion, []):
                score = diagnosis.cf * measure.eficacia
                existing = best.get(measure.name)
                if existing is None or score > existing.score:
                    best[measure.name] = Recommendation(
                        name=measure.name,
                        custo=measure.custo,
                        prazo=measure.prazo,
                        eficacia=measure.eficacia,
                        observacao=measure.observacao,
                        diagnosis=diagnosis.conclusion,
                        score=round(score, 3),
                        priority=self._priority(score),
                    )
        return sorted(best.values(), key=lambda rec: -rec.score)[:top]

    @staticmethod
    def _priority(score: float) -> str:
        if score >= 0.6:
            return "alta"
        if score >= 0.4:
            return "media"
        return "baixa"
