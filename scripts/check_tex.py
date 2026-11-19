"""Checagem rapida de sintaxe Beamer: ambientes e parenteses.

Uso: uv run python scripts/check_tex.py [caminho.tex]
"""

from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

DEFAULT = Path("docs/apresentacao.tex")
BEGIN = re.compile(r"\\begin\{([^}]*)\}")
END = re.compile(r"\\end\{([^}]*)\}")


def scan(text: str) -> list[str]:
    """Retornar avisos de desbalanceamento de ambientes e parenteses."""
    problems = []

    begins = Counter(BEGIN.findall(text))
    ends = Counter(END.findall(text))
    for name in sorted(set(begins) | set(ends)):
        if begins[name] != ends[name]:
            problems.append(f"ambiente desbalanceado: {name} ({begins[name]} x {ends[name]})")

    balance = 0
    for line in text.splitlines():
        if line.lstrip().startswith("%"):
            continue
        balance += line.count("{") - line.count("}")
    if balance:
        problems.append(f"chaves desbalanceadas: saldo {balance}")

    return problems


def main() -> int:
    """Executar a checagem e devolver 1 se houver problemas."""
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    text = path.read_text(encoding="utf-8")
    problems = scan(text)
    print(f"{path}: {text.count(chr(92) + 'begin{frame}')} frames")
    for problem in problems:
        print("  aviso:", problem)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
