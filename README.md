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
| Calibração | `src/setrafego/inference/calibration.py` | Ajuste dos CF pelo veredito do especialista |
| Auditoria | `src/setrafego/inference/audit.py` | Consistência da base: duplicação, contradição, cobertura |
| Fontes externas | `src/setrafego/sources/` | OpenStreetMap (Overpass) e planilha de levantamento de campo |
| Relatório | `src/setrafego/ui/relatorio_md.py` | Laudo em Markdown para entrega |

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

# calibrar os CF com o veredito do especialista
uv run setrafego calibrar --feedback data/feedback_especialista.csv --out data/rules_calibradas.json

# auditar a consistência da base de regras
uv run setrafego auditar --out docs/auditoria_base.txt

# importar fatos de uma interseção real (OpenStreetMap)
uv run setrafego origem --lat -19.9291 --lon -43.9387 --out data/casos/caso_draft.json

# mesclar o geometry do OSM com uma planilha de levantamento de campo
uv run setrafego levantamento --csv data/levantamento_campo.csv --base data/casos/caso_draft.json

# gerar o laudo em Markdown
uv run setrafego relatorio --caso data/casos/caso_01.json --out docs/relatorios/caso_01.md
```

A demonstração automatizada roda três casos de perfis distintos (saturada, pedestre,
ociosa) com a base calibrada e escreve os laudos em `docs/relatorios/`:

```bash
uv run python scripts/demo.py
```

## Validação e testes

```bash
uv run pytest
uv run ruff check .
```

O comando `validar` compara os diagnósticos do sistema com os de um especialista humano
para cada caso em `data/casos/` e reporta a precisão global.

## Base do conhecimento

As 38 regras atuais estão organizadas por cinco assuntos: **demanda**, **timing**,
**pedestre**, **segurança** e **geometria**. Cada regra tem um fator de certeza e uma
fonte (HCM, Green Book/ITE, Webster, Manual Brasileiro de Sinalização). Regras cujo
antecedente é outra conclusão (por exemplo `prioridade_pedestre_alta`) demonstram o
encadeamento para frente.

### Calibração dos fatores de certeza

O CF inicial vem da literatura. A calibração usa o veredito do especialista sobre cada
regra em casos reais:

```
evidencia = (confirma - contradiz) / (confirma + contradiz + 1)
CF_calibrado = min(0.95, CF_original * (1 + evidencia))
```

O teto de 0.95 é deliberado: um sistema especialista não deve afirmar certeza absoluta.
Regras contraditadas perdem confiança e, abaixo do limiar de relevância (0.2), deixam
de contribuir ao diagnóstico. Exemplo: R013 (`falta_coordenacao`) caiu de 0.50 para 0.17
depois de dois vereditos contrários, eliminando um diagnóstico falso.

### Auditoria de consistência

`auditar` verifica IDs duplicados, CF fora de `(0, 1]`, regras sem condição, condições
sobre atributos inexistentes, regras redundantes ou contraditórias, conclusões sem
medida associada, medidas nunca acionadas e atributos do domínio nunca utilizados. O
resultado é salvo em `docs/auditoria_base.txt`.

## Dados

| Arquivo | Conteúdo |
|---|---|
| `data/regras_experto.csv` | Regras tal como preenchidas pelo especialista |
| `data/feedback_especialista.csv` | Vereditos usados na calibração |
| `data/rules_calibradas.json` | Base com CF ajustados |
| `data/casos/caso_01..04.json` | Casos de validação sintéticos |
| `data/casos/caso_05.json` | Interseção real: geometria do OSM, volumetria ilustrativa |
| `data/levantamento_campo.csv` | Modelo de planilha de campo (atributo, valor, fonte) |
| `data/fixtures/osm_intersecao.json` | Resposta Overpass salva, para rodar offline |

> **Aviso sobre o caso 05.** A geometria vem do OpenStreetMap; volumetria, fila, atraso
> e acidentes são valores ilustrativos de um levantamento de modelo. Substituir por
> medições reais antes de usar o laudo em decisões de engenharia.

## Documentação

- `PLANO.md` — escopo, cronograma e critérios de validação do trabalho.
- `docs/auditoria_base.txt` — relatório da auditoria da base.
- `docs/calibracao.txt` — efeito da calibração sobre cada regra.
- `docs/relatorios/` — laudos Markdown gerados pela demo.
- `docs/relatorio_modelo.md` — estrutura do relatório final da disciplina.
- `docs/roteiro_demo.md` — roteiro para a apresentação em sala.
- `docs/apresentacao.tex` — slides Beamer (25 frames) para compilar no Overleaf.

### Apresentação em LaTeX

`docs/apresentacao.tex` compila direto no Overleaf (engine `pdflatex`), sem
arquivos externos: diagramas da arquitetura e do ciclo de inferência são TikZ
inline. Para compilar localmente, se houver TeX instalado:

```bash
pdflatex docs/apresentacao.tex
```

Verificação rápida de balanceamento de ambientes e chaves:

```bash
uv run python scripts/check_tex.py
```
