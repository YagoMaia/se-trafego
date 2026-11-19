# SE-TRAFEGO

Sistema especialista de **diagnóstico e recomendação de medidas de engenharia de tráfego
para interseções semaforizadas**, desenvolvido para a disciplina *Sistemas Especialistas*.

O sistema recebe fatos observados em campo (volumes, capacidade, timing semafórico,
pedestres, acidentes, geometria) e devolve:

1. um **diagnóstico** ordenado por confiança;
2. **medidas de engenharia** priorizadas por custo, prazo e eficácia;
3. a **cadeia de raciocínio** que levou a cada conclusão (explicabilidade).

## Arquitetura

| Componente | Onde está | Papel |
|---|---|---|
| Dicionário do domínio | `src/setrafego/domain/facts.py` | Define atributos, tipos e restrições dos fatos |
| Meta-inferência numérica | `src/setrafego/domain/calculos.py` | Webster, v/c, verde de pedestre, LOS |
| Base de conhecimento | `src/setrafego/knowledge/rules.json` | Regras de produção `quando -> então (CF)` |
| Frames de medidas | `src/setrafego/knowledge/measures.json` | Custo, prazo e eficácia de cada medida |
| Motor de inferência | `src/setrafego/inference/engine.py` | Encadeamento para frente, ciclo reconhecer/resolver/actuar |
| Incerteza | `src/setrafego/inference/certainty.py` | Combinação de fatores de certeza (MYCIN) |
| Explicação | `src/setrafego/inference/explain.py` | Reconstrução da cadeia de raciocínio |
| Aquisição do conhecimento | `src/setrafego/ingestao.py` | Planilha do especialista (CSV) -> `rules.json` |

## Como usar

```bash
uv sync

# converter a planilha do especialista em base de regras
uv run setrafego ingestar --csv data/regras_experto.csv --out src/setrafego/knowledge/rules.json

# diagnosticar um caso
uv run setrafego diagnostico --caso data/casos/caso_01.json --explicar

# entrevista guiada (só pergunta o que as regras precisam)
uv run setrafego entrevista --assunto pedestre

# listar a base de conhecimento
uv run setrafego regras --assunto seguranca

# validar contra os casos com diagnóstico esperado por especialista
uv run setrafego validar
```

## Validação e testes

```bash
uv run pytest
uv run ruff check .
```

O comando `validar` compara os diagnósticos do sistema com os de um especialista humano
para cada caso em `data/casos/` e reporta a precisão global.

## Base do conhecimento

As 36 regras atuais estão organizadas por cinco assuntos: **demanda**, **timing**,
**pedestre**, **segurança** e **geometria**. Cada regra tem um fator de certeza e uma
fonte (HCM, Green Book/ITE, Webster, Manual Brasileiro de Sinalização). Regras cujo
antecedente é outra conclusão (por exemplo `prioridade_pedestre_alta`) demonstram o
encadeamento para frente.
