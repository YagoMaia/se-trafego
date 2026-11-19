"""Verificacion simple de equilibrio de ambientes en el .tex."""

import re
from collections import Counter
from pathlib import Path

src = Path("docs/apresentacao.tex").read_text(encoding="utf-8")

begins = Counter(re.findall(r"\\begin\{([^}]*)\}", src))
ends = Counter(re.findall(r"\\end\{([^}]*)\}", src))

bad = {k: (begins[k], ends[k]) for k in set(begins) | set(ends) if begins[k] != ends[k]}
print("ambientes desbalanceados:", bad)
print("diferencia de llaves:", src.count("{") - src.count("}"))
print("frames:", src.count("\\begin{frame}"))
print("tikzpicture:", src.count("\\begin{tikzpicture}"))
print("lstlisting:", src.count("\\begin{lstlisting}"))
print("columns:", src.count("\\begin{columns}"), src.count("\\end{columns}"))
