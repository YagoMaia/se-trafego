"""Demonstracao automatizada do SE-TRAFEGO para a apresentacao da disciplina.

Executa tres casos de perfis distintos com a base calibrada, imprime o
diagnostico resumido e gera os relatorios Markdown em docs/.

Uso: uv run python scripts/demo.py
"""

from __future__ import annotations

import json
from pathlib import Path

from setrafego.domain.facts import validate_facts
from setrafego.inference.engine import InferenceEngine
from setrafego.inference.knowledge import load_measures, load_rules
from setrafego.ui.relatorio_md import write_markdown
from setrafego.ui.report import render_report

RULES = Path("data/rules_calibradas.json")
MEASURES = Path("src/setrafego/knowledge/measures.json")
CASES = [
    Path("data/casos/caso_01.json"),
    Path("data/casos/caso_03.json"),
    Path("data/casos/caso_04.json"),
]
REPORTS = Path("docs/relatorios")


def main() -> None:
    """Rodar os casos de demonstracao e escrever os relatorios."""
    engine = InferenceEngine(load_rules(RULES), load_measures(MEASURES))
    for case in CASES:
        with case.open(encoding="utf-8") as handle:
            payload = json.load(handle)
        result = engine.run(validate_facts(payload["fatos"]))
        name = payload.get("nome", case.stem)
        print(render_report(result, show_explanation=False))
        print()
        write_markdown(result, name, REPORTS / f"{case.stem}.md", payload.get("fontes"))
        print(f"-> relatório salvo em {REPORTS / f'{case.stem}.md'}\n")


if __name__ == "__main__":
    main()
