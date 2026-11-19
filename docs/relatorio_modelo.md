# SE-TRAFEGO — Relatório do sistema especialista

**Disciplina:** Sistemas Especialistas — Prof. Nilton Alves Maia
**Aluno:** *(preencher)*
**Domínio:** diagnóstico e prescrição de medidas em interseções semaforizadas urbanas

Este documento é o modelo do relatório entregue. Os números já refletem o estado
atual do sistema; os marcadores `*(preencher)*` são dados que dependem da coleta de
campo e do especialista consultado.

---

## 1. Introdução

Interseções semaforizadas concentram a maior parte dos problemas de circulação
urbana: saturação, atraso, conflito veículo-pedestre e acidentes. O diagnóstico
depende de conhecimento de especialistas (HCM, Green Book da ITE, fórmula de
Webster, Manual Brasileiro de Sinalização) aplicado de forma heurística: "se v/c
está acima de 0,9 e o atraso médio passa de 80 s, a interseção está em colapso".

SE-TRAFEGO automatiza esse raciocínio. Não é um modelo estatístico nem uma
calculadora: é um sistema especialista clássico, com base de conhecimento
explícita, motor de inferência próprio, tratamento de incerteza e explicação da
cadeia de raciocínio.

**Objetivos**

1. Diagnosticar os problemas de uma interseção a partir de fatos observados.
2. Prescrever medidas de engenharia ordenadas por prioridade, custo e prazo.
3. Justificar cada conclusão (explicabilidade).

---

## 2. Representação do conhecimento

### 2.1 Regras de produção

O conhecimento é representado como `(atributo operador valor)`, conectados por
AND (`;`) e OR (`|`):

```
R001  demanda    grau_saturacao >= 0.90; delay_medio_s > 80  ->  congestao_critica  CF 0.85
```

A condição não é avaliada com `eval`. Cada condição vira um objeto `Condition`
(atributo, operador, valor ou expressão). Expressões aritméticas no lado direito
(`ciclo_atual_s < ciclo_webster_s - 10`) são validadas por regex antes de serem
resolvidas, o que evita execução arbitrária de código.

**Justificativa da escolha:** a forma `IF … THEN … CF` corresponde diretamente ao
modo como o engenheiro formula sua heuristic, e permite auditar regra por regra —
algo que uma rede neural não permite.

### 2.2 Frames de medidas

Cada diagnóstico aponta para um conjunto de medidas com atributos `custo`,
`prazo`, `eficácia` e `observação`. Isso demonstra representação por frames
além das regras.

```json
"conflito_pedestre_agudo": [
  {"name": "Travessia semaforizada com tempo exclusivo de pedestre",
   "custo": "médio", "prazo": "curto", "eficacia": 0.8}
]
```

### 2.3 Dicionário do domínio e meta-inferência

Atributos são declarados com tipo, faixa e valores válidos (`facts.py`), de modo
que uma entrada inconsistente é rejeitada antes de entrar no motor.

Alguns fatos não são observados, e sim **calculados**, e participam da inferência
como qualquer outro:

| Fato derivado | Fórmula |
|---|---|
| `grau_saturacao` | `volume / capacidade` |
| `ciclo_webster_s` | `(3N + 8v/c)/(1 - v/c)`, limitado a 180 s |
| `excesso_ciclo_s` | `ciclo_atual - ciclo_webster` |
| `verde_pedestre_necessario_s` | `3 + largura / 1.2` (LTSC) |
| `deficit_verde_pedestre_s` | `necessário - verde efetivo` |
| `los_semaforica` | faixa de atraso médio (A–F) |
| `participacao_pedestre_acidentes` | `acidentes pedestre / total` |

O limite de 180 s no ciclo de Webster é uma decisão consciente: a fórmula diverge
quando v/c → 1, e um ciclo infinito não é uma recomendação engenhável.

---

## 3. Motor de inferência

Encadeamento para frente (forward chaining), no ciclo clássico:

1. **Reconhecer** — identificar regras aplicáveis ao contexto.
2. **Resolver** — combinar as contribuições de regras que concluem o mesmo fato.
3. **Atuar** — inserir a nova crença no contexto e reiniciar.

O motor termina quando nenhuma regra dispara (ponto fixo). Como o contexto é
atualizado dentro da mesma passada, conclusões intermediárias alimentam regras
subsequentes: `conflito_pedestre_agudo` aparece como antecedente de outras
regras de prescrição. A auditoria mede essa profundidade: **2 níveis** na base
atual.

Regras já disparadas não são reavalidas, o que evita ciclos e garante terminação
(limite de 20 ciclos, nunca atingido nos casos de teste).

---

## 4. Tratamento da incerteza

Cada regra tem um fator de certeza `CF ∈ (0, 1]` e os antecedentes também carregam
confiança: fatos observados valem 1, conclusões inferidas valem seu CF acumulado.

```
CF_contribuído = CF_regra × CF_antecedente

CF_combinado(CF1, CF2) = CF1 + CF2 − CF1·CF2                     (mesmo sinal)
                       = (CF1 + CF2) / (1 − min(|CF1|,|CF2|))     (sinais opostos)
```

Exemplo: duas regras concluem `conflito_pedestre_agudo` com 0.80 e 0.60 →
CF final 0.92. Assim o sistema ganha confiança quando evidências independentes
convergem, e perde confiança quando fontes divergem.

**Limiares adotados**

| Limiar | Significado |
|---|---|
| CF < 0.2 | irrelevante: a regra não é registrada |
| CF ≥ 0.5 | diagnóstico adotado e reportado |
| CF ≥ 0.6 | recomendação de prioridade alta |
| CF ≥ 0.4 | recomendação de prioridade média |

### 4.1 Calibração pelo especialista

Os CF iniciais vêm da literatura. A calibração ajusta esses valores com vereditos
registrados em `data/feedback_especialista.csv` (`confirma`, `contradiz`, `neutro`):

```
evidencia    = (confirma − contradiz) / (confirma + contradiz + 1)
CF_calibrado = min(0.95, CF_original × (1 + evidencia))
```

O teto de 0,95 é intencional: um especialista humano nunca afirma certeza
absoluta. Efeitos observados na base atual:

| Regra | CF original | CF calibrado | Motivo do especialista |
|---|---|---|---|
| R013 `falta_coordenacao` | 0.50 | 0.17 | "Semáforos do eixo já operam desfaseados" — diagnóstico falso |
| R002 `congestao_significativa` | 0.70 | 0.35 | redundante quando o LOS já é F |
| R020 `conflito_pedestre_agudo` | 0.80 | 0.95 | confirmada em dois casos independentes |

R013 caiu abaixo do limiar de relevância e deixou de contribuir: o sistema
parou de diagnosticar falta de coordenação em interseções isoladas.

---

## 5. Auditoria da base de conhecimento

Um sistema especialista só é confiável se sua base é verificável. O comando
`auditar` verifica:

- IDs duplicados, CF fora de `(0, 1]`, regras sem condição;
- condições sobre atributos que não existem no domínio;
- regras redundantes (mesmas condições, mesma conclusão);
- contradições (mesmas condições, conclusões diferentes);
- conclusões sem medida associada;
- medidas nunca acionadas;
- atributos do domínio nunca usados (com fechamento: `capacidade_veh_h` é usado
  ainda que só entre pela derivação de `grau_saturacao`);
- profundidade máxima do encadeamento.

Resultado atual: **38 regras, 0 problemas bloqueantes**.

---

## 6. Aquisição do conhecimento

O especialista não programa. Ele preenche uma planilha:

```
id,assunto,condicao,conclusao,cf,fonte
R001,demanda,"grau_saturacao >= 0.90; delay_medio_s > 80",congestao_critica,0.85,"HCM 6th ed."
```

O comando `ingestar` converte para o JSON consumido pelo motor. A planilha
`data/regras_experto.csv` é a fonte de verdade; o JSON é uma materialização.

Fatos de entrada vêm de três fontes:

| Fonte | Comando | Cobertura |
|---|---|---|
| OpenStreetMap (Overpass) | `origem` | tipo de via, faixas, velocidade, presença de semáforo |
| Planilha de campo | `levantamento` | volumes, timing, fila, atraso, acidentes |
| Entrevista guiada | `entrevista` | atributos que as regras precisam, pergunta por pergunta |

Cada fato guarda sua proveniência, e o relatório informa o que é medido e o que é
estimado.

---

## 7. Validação

### 7.1 Comparação com especialista humano

Cinco casos em `data/casos/` têm lista de diagnósticos esperados definidos por
especialista. O comando `validar` compara:

| Caso | Perfil | Esperado | Recuperado |
|---|---|---|---|
| caso_01 | arterial saturada, v/c 1.06 | 4 | 4 |
| caso_02 | residencial, acidentes e velocidade | 4 | 4 |
| caso_03 | conflito pedestre, verde insuficiente | 4 | 4 |
| caso_04 | semáforo ocioso, ciclo excessivo | 2 | 2 |
| caso_05 | interseção real (geometria OSM) | 4 | 4 |
| **Global** | | **18** | **18 (1.00)** |

Diagnósticos "extras" são esperados e desejáveis: são conclusões intermediárias
que o especialista não listaria por economia, mas que sustentam as medidas. O que
importa é a **cobertura** dos diagnósticos relevantes.

### 7.2 Testes automatizados

`pytest` cobre o motor, as fórmulas de CF, o cálculo de Webster e LTSC, a parsing
de condições, a calibração, a auditoria, os adaptadores de fonte e o relatório:
**63 testes**. A base calibrada mantém a mesma precisão da base original.

---

## 8. Limitações

- Base de 38 regras: cobre os problemas mais comuns, não todos os casos de
  interseções complexas (rotatórias, interseções com viadutos, transportes
  coletivos).
- Volumetria e acidentabilidade não vêm de sensores: sem levantamento de campo o
  diagnóstico é tão bom quanto os dados informados.
- O modelo não simula o tráfego (não substitui SUMO/PTV); prescreve, não prova.
- CF calibrado com um único especialista: a generalização depende de mais
  vereditos, preferentemente de mais de um profissional.

---

## 9. Conclusão

O sistema demonstra os elementos que a disciplina exige: representação do
conhecimento em regras de produção, meta-inferência numérica, encadeamento para
frente com resolução de conflitos, incerteza com fatores de certeza, aquisição de
conhecimento por planilha, validação contra especialista e explicabilidade
auditável. O diferencial frente a um modelo estatístico é que cada recomendação
pode ser rastreada até as regras e fatos que a produziram.

---

## Anexo A — Comandos usados na apresentação

```bash
uv run setrafego ingestar --csv data/regras_experto.csv --out src/setrafego/knowledge/rules.json
uv run setrafego calibrar
uv run setrafego auditar --out docs/auditoria_base.txt
uv run setrafego diagnostico --caso data/casos/caso_01.json --explicar
uv run setrafego entrevista --assunto pedestre
uv run setrafego validar
uv run python scripts/demo.py
```
