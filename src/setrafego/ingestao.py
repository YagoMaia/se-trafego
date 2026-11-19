"""Aquisicao do conhecimento: planilha do especialista -> base de regras JSON.

Este modulo materializa a etapa de engenharia de conhecimento: o engenheiro de
trafego preenche uma planilha simples e o sistema converte para o formato que o
motor de inferencia consome, sem que o especialista precise programar.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from setrafego.inference.knowledge import rule_from_csv_row


def ingest(csv_path: Path, output_path: Path) -> int:
    """Ler a planilha de regras e escrever o catalogo JSON. Retorna o total."""
    with csv_path.open(encoding="utf-8", newline="") as handle:
        rules = [rule_from_csv_row(row) for row in csv.DictReader(handle)]

    def dump(condition) -> dict[str, Any]:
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

    payload = [
        {
            "id": rule.id,
            "assunto": rule.assunto,
            "quando": {
                "all": [dump(c) for c in rule.all_conditions],
                "any": [dump(c) for c in rule.any_conditions],
            },
            "entao": {"conclusao": rule.conclusion, "cf": rule.cf},
            "fonte": rule.fonte,
        }
        for rule in rules
    ]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
    return len(payload)


def main() -> None:
    """Ponto de entrada da linha de comando de ingestao."""
    import argparse

    parser = argparse.ArgumentParser(description="Converter CSV do especialista em rules.json")
    parser.add_argument("--csv", type=Path, default=Path("data/regras_experto.csv"))
    parser.add_argument("--out", type=Path, default=Path("data/rules.json"))
    args = parser.parse_args()
    total = ingest(args.csv, args.out)
    print(f"{total} regra(s) convertidas para {args.out}")


if __name__ == "__main__":
    main()
