# Plano do Sistema Especialista — Engenharia de Tráfego

**Disciplina:** Sistemas Especialistas (Prof. Nilton Alves Maia)
**Linguagem:** Python 3.11+
**Público-alvo do sistema:** engenheiro de tráfego / técnico de secretaria de transporte

**Escopo decidido:** diagnóstico de interseções semaforizadas · SE clássico (regras de produção + fator de certeza + explicação, motor de inferência próprio) · interface CLI em modo entrevista · prazo 2–3 semanas.

---

## 1. Ideia central

> **SE-TRAFEGO — Sistema Especialista de Diagnóstico e Recomendação de Medidas de Engenharia de Tráfego para Interseções Urbanas.**

O sistema recebe um conjunto de observações de campo de uma interseção (volumes, capacidade, acidentes, travessia de pedestres, timing semafórico, características geométricas) e produz:

1. um **diagnóstico** (ex.: "congestão crítica por falta de verde", "conflito pedestre-veicular", "excesso de velocidade em área residencial");
2. uma **hierarquia de recomendações** de engenharia (reprogramação semafórica, canalização, calming, ilha de travessia, reforço de sinalização) com **prioridade e custo relativo**;
3. a ** cadeia de reasoning** ("por que o sistema concluiu isso"), item essencial para a avaliação da disciplina.

Esse tema é ideal porque:
- é um domínio onde existe conhecimento normativo real (HCM, Manual da ITE, manuals de sinalização, formula de Webster) → fácil de transformar em regras;
- o conhecimento do especialista é heuristic ("se X, geralmente Y") → encaixa perfeitamente em regras de produção com incerteza;
- gera um demo visual e auditável em 15 minutos de apresentação.

---

## 2. Temas alternativos (caso o professor prefira outro recorte)

| Tema | Complexidade | Pontos a favor | Riscos |
|---|---|---|---|
| **Diagnóstico de interseções semaforizadas** (recomendado) | Média | Normas claras, regras fáceis de justificar, demo simples | Exige dados plausíveis de entrada |
| **Identificação de pontos críticos de acidentes (black spots) e medidas de calming** | Média | Forte apelo social; dados de acidentes disponíveis (GDDP/DETRAN) | Dependência de dados externos |
| **Dimensionamento de interseção (ciclo, verde, coordenacao)** | Baixa-média | Puramente formulas; motor de inferência simples | Parece "calculadora", não "especialista" |
| **Escolha modal / planejamento transporte** | Alta | Escopo amplo | Difícil de fechar em um semestre |

Recomendo o **Tema 1**, com elementos do Tema 2 embutidos (regras de segurança), porque cobre diagnóstico + prescrição, que é o coração de um sistema especialista.

---

## 3. Arquitetura

```
              +---------------------------+
Usuario  ---> |  Interface (CLI / Streamlit) |
              +---------------------------+
                          |
                          v
              +---------------------------+
              |  Base de fatos            |  (atributos da interseção, com valor e CF)
              +---------------------------+
                          |
                          v
              +---------------------------+
              |  Motor de inferencia      |  (forward chaining, ciclo match-resolve-act)
              |  - agenda de regras       |
              |  - propagacao de CF       |
              |  - trace de explicacao    |
              +---------------------------+
                          |
                          v
              +---------------------------+
              |  Base de conhecimento     |  (regras em JSON/CSV + frames de medidas)
              +---------------------------+
                          |
                          v
              +---------------------------+
              |  Explicador + Relatorio   |  (diagnostico, recomendações, "por quê")
              +---------------------------+
```

### 3.1 Componentes que o professor provavelmente espera ver

1. **Representação do conhecimento** — regras de produção `IF <condição> THEN <concluso> CF`. Justificar a escolha (razão: naturalidade, similaridade ao raciocínio humano do engenheiro).
2. **Motor de inferência** — encadeamento para frente (forward chaining) com ciclo *reconhecimento → resolução de conflitos → atuação*. Explicar o strategy de resolução de conflitos (ex.: regra com maior CF vence).
3. **Tratamento da incerteza** — fator de certeza (MYCIN/EXPERT-style, CF ∈ [-1, 1]) com as fórmulas de combinação. É o "diferencial" que separa um if-else de um sistema especialista.
4. **Explicabilidade** — comando `por quê` (por que uma regra foi ativada/descartada), indispensável em SE.
5. **Aquisição do conhecimento** — demonstrar que regras vêm de um CSV preenchido por especialista e são convertidas em JSON (mostra engenharia de conhecimento, não só código).
6. **Validação** — casos-teste com respostas de um especialista humano e comparação com o output do sistema.

---

## 4. Base de conhecimento (esqueleto real)

### 4.1 Fatos / atributos de entrada

| Grupo | Atributo | Exemplo |
|---|---|---|
| Demanda | `volume_veiculos_veh_h` (por abordagem) | 1450 |
| Demanda | `volume_pedestres_peds_h` | 120 |
| Geometria | `n_faixas`, `largura_via_m`, `tipo_via` (arterial/coletora/local) | 2, 12 m, arterial |
| Controle | `tem_semaforo`, `ciclo_atual_s`, `verde_principal_s`, `desfase_s` | sim, 90, 35, 12 |
| Operacional | `grau_saturacao` (v/c), `fila_max_m`, `delay_medio_s` | 0.94, 90 m, 95 s |
| Segurança | `acidentes_5anos`, `acidentes_com_pedestre`, `velocidade_nominal_kmh` | 14, 6, 60 |
| Contexto | `area` (residencial/comercial), `presenca_escola/hospital`, `visibilidade_boa` | residencial, sim |

### 4.2 Exemplos de regras (trecho da base)

```json
{
  "id": "R012",
  "assunto": "congestao",
  "if": ["grau_saturacao >= 0.90", "delay_medio_s > 80"],
  "then": {"conclusao": "congestao_critica", "cf": 0.85},
  "fonte": "HCM 6th ed., cap. 19 (LOS F)"
},
{
  "id": "R013",
  "assunto": "congestao",
  "if": ["tem_semaforo == true", "ciclo_atual_s < ciclo_webster_s"],
  "then": {"conclusao": "ciclo_subdimensionado", "cf": 0.70},
  "fonte": "Formula de Webster (1958)"
},
{
  "id": "R040",
  "assunto": "pedestre",
  "if": ["volume_pedestres_peds_h > 100", "acidentes_com_pedestre >= 3"],
  "then": {"conclusao": "conflito_pedestre_agudo", "cf": 0.80},
  "fonte": "ITE Traffic Engineering Handbook"
},
{
  "id": "R061",
  "assunto": "calming",
  "if": ["area == 'residencial'", "velocidade_nominal_kmh >= 50", "acidentes_5anos >= 8"],
  "then": {"conclusao": "excesso_velocidade_zona_residencial", "cf": 0.75}
}
```

### 4.3 Regras de prescrição (de diagnóstico → medida)

```
R080: congestao_critica AND ciclo_subdimensionado
      -> recomendar "reprogramação do plano semafórico (Webster + verde pedestrianizado)"
      prioridade = alta, custo = baixo

R081: conflito_pedestre_agudo
      -> recomendar "ilha de refúgio + travessia semaforizada com LTSC"
      prioridade = alta, custo = médio

R082: excesso_velocidade_zona_residencial
      -> recomendar "lombadas/chicane + limitação a 30 km/h + radar educativo"
      prioridade = média, custo = médio
```

Cada medida pode ser um **frame** (atributos: custo, prazo, eficácia esperada, requisitos), demonstrando representação por frames além das regras.

### 4.4 Combinação de incerteza

Usar a regra clássica de MYCIN:

```
CF_combine(CF1, CF2) = CF1 + CF2 - CF1*CF2        (ambos positivos)
                    = (CF1 + CF2) / (1 - min(|CF1|,|CF2|))  (sinais opostos)
```

Exemplo: "congestão crítica" chega por duas regras (0.85 e 0.50) → CF final 0.925. Isso demonstra *propagação* e *metainference*, óptimo para a prova.

---

## 5. Estrutura de código proposta

```
sistema_especialista/
├── README.md
├── requirements.txt
├── src/
│   ├── knowledge/
│   │   ├── rules.json          # base de regras
│   │   ├── measures.json       # frames de medidas
│   │   └── ingestao.py         # CSV do especialista -> rules.json
│   ├── inference/
│   │   ├── engine.py           # match / resolve / act
│   │   ├── certainty.py        # CF e combinacao
│   │   └── explain.py          # trace de inferencia
│   ├── domain/
│   │   ├── facts.py            # validacao dos atributos (pydantic)
│   │   └── calculos.py         # Webster, v/c, delay (fatos derivados)
│   ├── ui/
│   │   ├── cli.py              # modo entrevista (ask-the-user)
│   │   └── app.py              # Streamlit (opcional)
│   └── main.py
├── tests/
│   ├── test_engine.py
│   ├── test_certainty.py
│   └── test_cases.py           # casos de validacao
├── data/
│   ├── casos_teste.csv         # 20 interseções reais/sintéticas
│   └── especialista_answers.csv
└── docs/
    ├── relatorio.md
    └── apresentacao.pdf
```

Dependências mínimas: `pandas`, `pydantic`, `pytest`. Streamlit opcional. **Nenhuma biblioteca de IA externa** — o motor de inferência deve ser escrito à mão (é o objetivo pedagógico da disciplina).

---

## 6. Escopo do MVP (2–3 semanas)

Para caber no prazo, o sistema fecha com:

| Elemento | Quantidade no MVP |
|---|---|
| Assuntos na base de conhecimento | 6: demanda, capacidade, timing semafórico, pedestres, segurança, geometria/sinalização |
| Regras de produção | 35–45 |
| Atributos de entrada | 18 |
| Diagnósticos possíveis | 8 (congestão crítica, ciclo subdimensionado, verde insuficiente, conflito pedestre, excesso de velocidade, fila desbalanceada, sinalização deficiente, conflito geométrico) |
| Medidas prescritivas (frames) | 12, com custo/prazo/eficácia |
| Casos de validação | 10 interseções (3 reais + 7 sintéticas) |
| Testes unitários | ~20 |

**Não entra no MVP** (menciona como "trabalho futuro"): fuzzy logic, CBR, aprendizado de máquina, integração com SUMO/PTV.

---

## 7. Cronograma dia a dia (3 semanas)

### Semana 1 — conhecimento e estrutura
- **D1:** Definir lista final de atributos (18) e diagnósticos (8). Documentar fonte de cada regra (HCM, ITE, Webster, manuais brasileiros).
- **D2–D3:** Escrever as 35–45 regras em CSV (formato do especialista) e converter em `rules.json`. Criar os 12 frames de medidas.
- **D4:** Implementar `facts.py` (validação com pydantic) e `calculos.py` (v/c, ciclo de Webster, delay, verde mínimo de pedestre) → **fatos derivados** são uma boa demonstração de metainferência.
- **D5:** Esqueleto do motor: parsing das condições, matching, agenda. Testes unitários básicos.

### Semana 2 — inferência e incerteza
- **D6–D7:** Forward chaining completo (ciclo *reconhecer → resolver conflito → atuar*), propagação de CF, cálculo de confiança final por diagnóstico.
- **D8:** Mapa de tracé (trace) de inferência + comando `por quê`. Detector de regras contraditórias.
- **D9:** CLI de entrevista: o sistema pergunta atributos conforme o assunto, aceita arquivo de fatos (`--facts caso1.json`) e imprime relatório.
- **D10:** Rodar os 10 casos, ajustar CF, cobrir bugs. `pytest` verde.

### Semana 3 — validação e entrega
- **D11–D12:** Validação: tabela comparativa SE × especialista humano, cálculo de precisão. Captura de 2–3 telas de explicação para o relatório.
- **D13:** Relatório escrito (introdução, representação do conhecimento, motor, incerteza, validação, limitações).
- **D14:** Apresentação + demo ao vivo com três interseções de perfis distintos.

Se sobrarem dias: adicionar um segundo modo (relatório em Markdown/PDF) ou gráficos de delay/LOS.

---

## 8. Como validar (ponto que costuma valer nota)

- **Precisão por caso:** % de diagnósticos do SE que coincidem com os do especialista humano (meta: ≥ 80% em 20 casos).
- **Testes unitários do motor:** casos onde encadeamento é trivial e casos onde há conflito de regras.
- **Análise de consistência:** detector de regras contraditórias (mesma condição, conclusões opostas).
- **Estudo de caso:** uma interseção real (pode ser uma da sua cidade) com dados levantados ou extraídos de fonte aberta.

---

## 9. Diferenciais para a apresentação

1. **Modo entrevista**: o sistema pergunta só o necessário (decide qual atributo perguntar conforme o assunto), não um formulário estático.
2. **Botão "por quê"**: mostra a cadeia de regras ativadas com CF parcial — visual e memorável.
3. **Aquisição de conhecimento**: mostrar o CSV do especialista → ingestão automática → regras JSON.
4. **Comparação honesta**: dizer que um modelo de ML não explicaria *por que* recommendou a medida; o SE explica.

---

## 10. Riscos e como mitigar

| Risco | Mitigação |
|---|---|
| Base de conhecimento rasa (10 regras) | Meta de 60–80 regras, organizadas por 6 assuntos |
| Dados de entrada inventados | Usar uma interseção real + justificativa explícita de origem |
| Virar "calculadora" | Manter incerteza, conflito de regras e explicação |
| Escopo grande demais | Definir 3 diagnósticos e 12 medidas no MVP; ampliar depois |

---

## 11. Checklist para começar hoje

- [ ] Escolher a interseção real para o caso de validação (definir como coletar volumes, timing e acidentes)
- [ ] Fixar a lista de 18 atributos e 8 diagnósticos
- [ ] Montar o CSV de regras (colunas: `id, assunto, condicao, conclusao, cf, fonte`)
- [ ] Criar o esqueleto de pastas e `requirements.txt`
- [ ] Escrever o primeiro teste: `test_certainty.py` com a fórmula de combinação de CF
- [ ] Implementar o motor mínimo (10 regras) e rodar um caso de ponta a ponta
