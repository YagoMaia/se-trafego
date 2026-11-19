"""Calibracao dos fatores de certeza a partir do feedback de um especialista.

O CF inicial de cada regra vem da literatura. A calibracao ajusta esse valor com
evidencia obtida em campo: o especialista, caso a caso, informa se a conclusao
da regra foi correta, incorreta ou irrelevante. A atualizacao usa uma estimativa
de Laplace sobre os vereditos, de modo que regras consistentemente confirmadas
ganham confiança e regras contraditadas a perdem.
"""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass, replace
from pathlib import Path

from setrafego.inference.certainty import clamp_cf
from setrafego.inference.knowledge import Rule, rule_to_dict

VEREDITOS = ("confirma", "contradiz", "neutro")
CF_CEILING = 0.95


@dataclass(frozen=True)
class Feedback:
    """Veredito de um especialista sobre uma regra em um caso concreto."""

    rule_id: str
    case_id: str
    verdict: str
    observacao: str = ""


@dataclass(frozen=True)
class Calibration:
    """Resultado da calibracao de uma regra."""

    rule_id: str
    cf_original: float
    cf_calibrated: float
    confirma: int
    contradiz: int
    neutro: int
    evidence: float


def load_feedback(path: Path) -> list[Feedback]:
    """Ler a planilha de feedback do especialista (CSV)."""
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    feedback: list[Feedback] = []
    for row in rows:
        verdict = row["veredito"].strip().lower()
        if verdict not in VEREDITOS:
            raise ValueError(f"veredito invalido em {row.get('id', '?')}: {verdict!r}")
        feedback.append(
            Feedback(
                rule_id=row["regra_id"].strip(),
                case_id=row["caso_id"].strip(),
                verdict=verdict,
                observacao=row.get("observacao", "").strip(),
            )
        )
    return feedback


def count_verdicts(feedback: list[Feedback]) -> dict[str, tuple[int, int, int]]:
    """Contar, por regra, quantos veredictos de cada tipo foram registrados."""
    counts: dict[str, list[int]] = {}
    for item in feedback:
        slot = counts.setdefault(item.rule_id, [0, 0, 0])
        slot[VEREDITOS.index(item.verdict)] += 1
    return {rule_id: (slot[0], slot[1], slot[2]) for rule_id, slot in counts.items()}


def calibrate(rules: list[Rule], feedback: list[Feedback]) -> list[Calibration]:
    """Ajustar o CF de cada regra conforme a evidencia do especialista.

    evidence = (confirma - contradiz) / (confirma + contradiz + 1)
    cf_calibrado = cf_original * (1 + evidence)
    Regras sem feedback permanecem inalteradas. O CF calibrado nunca chega a
    certeza absoluta: o teto adotado e 0.95.
    """
    counts = count_verdicts(feedback)
    result: list[Calibration] = []
    for rule in rules:
        confirma, contradiz, neutro = counts.get(rule.id, (0, 0, 0))
        evidence = (confirma - contradiz) / (confirma + contradiz + 1)
        result.append(
            Calibration(
                rule_id=rule.id,
                cf_original=rule.cf,
                cf_calibrated=min(CF_CEILING, clamp_cf(rule.cf * (1 + evidence))),
                confirma=confirma,
                contradiz=contradiz,
                neutro=neutro,
                evidence=round(evidence, 3),
            )
        )
    return result


def apply_calibration(rules: list[Rule], calibrations: list[Calibration]) -> list[Rule]:
    """Devolver uma nova base de regras com os CFs calibrados."""
    by_id = {calibration.rule_id: calibration for calibration in calibrations}
    return [
        replace(rule, cf=by_id[rule.id].cf_calibrated) if rule.id in by_id else rule
        for rule in rules
    ]


def write_rules(rules: list[Rule], output: Path) -> int:
    """Escrever a base calibrada em JSON. Retorna o numero de regras."""
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as handle:
        json.dump([rule_to_dict(rule) for rule in rules], handle, ensure_ascii=False, indent=2)
    return len(rules)


def render_calibration_report(calibrations: list[Calibration]) -> str:
    """Formatar o efeito da calibracao sobre cada regra ajustada."""
    changed = [item for item in calibrations if item.cf_original != item.cf_calibrated]
    if not changed:
        return "Nenhuma regra foi ajustada: nao havia feedback do especialista."
    lines = ["Regras calibradas pelo feedback do especialista", "-" * 62]
    for item in sorted(changed, key=lambda c: c.cf_calibrated - c.cf_original):
        lines.append(
            f"{item.rule_id}: CF {item.cf_original:.2f} -> {item.cf_calibrated:.2f} "
            f"(confirma {item.confirma}, contradiz {item.contradiz}, neutro {item.neutro})"
        )
    return "\n".join(lines)
