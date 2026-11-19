"""Aquisicao do conhecimento: planilha do especialista -> base de regras JSON.

Este modulo materializa a etapa de engenharia de conhecimento: o engenheiro de
trafego preenche uma planilha simples e o sistema converte para o formato que o
motor de inferencia consome, sem que o especialista precise programar.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from setrafego.inference.knowledge import rule_from_csv_row, rule_to_dict


def ingest(csv_path: Path, output_path: Path) -> int:
    """Ler a planilha de regras e escrever o catalogo JSON. Retorna o total."""
    with csv_path.open(encoding="utf-8", newline="") as handle:
        rules = [rule_from_csv_row(row) for row in csv.DictReader(handle)]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        import json

        json.dump([rule_to_dict(rule) for rule in rules], handle, ensure_ascii=False, indent=2)
    return len(rules)


def main() -> None:
    """Ponto de entrada da linha de comando de ingestao."""
    parser = argparse.ArgumentParser(description="Converter CSV do especialista em rules.json")
    parser.add_argument("--csv", type=Path, default=Path("data/regras_experto.csv"))
    parser.add_argument("--out", type=Path, default=Path("data/rules.json"))
    args = parser.parse_args()
    total = ingest(args.csv, args.out)
    print(f"{total} regra(s) convertidas para {args.out}")


if __name__ == "__main__":
    main()
