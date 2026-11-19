# SE-TRAFEGO — Diagnóstico: Caso 03 - Arterial com conflito pedestre

## 1. Resumo executivo

- Regras avaliadas sobre 22 fatos observados.
- 12 diagnóstico(s) confirmado(s) (CF ≥ 0.5).
- 12 medida(s) sugerida(s), ordenadas por prioridade.

## 2. Fatos de entrada

| Atributo | Valor | Fonte |
| --- | --- | --- |
| acidentes_5anos | 9 | informado pelo usuário |
| acidentes_com_pedestre | 6 | informado pelo usuário |
| capacidade_veh_h | 1400 | informado pelo usuário |
| ciclo_atual_s | 80 | informado pelo usuário |
| delay_medio_s | 60 | informado pelo usuário |
| desfase_s | 40 | informado pelo usuário |
| equipamentos_sensibles | não | informado pelo usuário |
| fila_max_m | 90 | informado pelo usuário |
| iluminacao_noturna | sim | informado pelo usuário |
| largura_travessia_m | 25 | informado pelo usuário |
| n_faixas | 3 | informado pelo usuário |
| n_fases | 4 | informado pelo usuário |
| sinalizacao_adequada | sim | informado pelo usuário |
| tem_semaforo | sim | informado pelo usuário |
| tempo_perdas_s | 10 | informado pelo usuário |
| tipo_via | arterial | informado pelo usuário |
| velocidade_nominal_kmh | 70 | informado pelo usuário |
| verde_principal_s | 15 | informado pelo usuário |
| visibilidade_boa | não | informado pelo usuário |
| volume_pedestres_peds_h | 250 | informado pelo usuário |
| volume_veiculos_veh_h | 1200 | informado pelo usuário |
| zoneamento | comercial | informado pelo usuário |

## 3. Fatos derivados (meta-inferência numérica)

| Fato calculado | Valor |
| --- | --- |
| grau_saturacao | 0.857 |
| ciclo_webster_s | 180 |
| excesso_ciclo_s | -100 |
| verde_pedestre_necessario_s | 23.8 |
| deficit_verde_pedestre_s | 8.8 |
| los_semaforica | E |
| participacao_pedestre_acidentes | 0.667 |

## 4. Diagnósticos

| # | Diagnóstico | Confiança | Leitura | Regras que contribuíram |
| --- | --- | --- | --- | --- |
| 1 | ciclo_subdimensionado | 0.95 | muito provável | R010 |
| 2 | verde_pedestre_insuficiente | 0.95 | muito provável | R012 |
| 3 | conflito_pedestre_agudo | 0.95 | muito provável | R020 |
| 4 | travessia_longa_sem_refugio | 0.95 | muito provável | R021 |
| 5 | velocidade_incompativel_pedestres | 0.95 | muito provável | R032 |
| 6 | prioridade_pedestre_alta | 0.90 | muito provável | R022 |
| 7 | travessia_semaforizada_necessaria | 0.90 | muito provável | R025 |
| 8 | visibilidade_deficiente | 0.83 | muito provável | R034 |
| 9 | nivel_servicio_degradado | 0.70 | provável | R046 |
| 10 | risco_velocidade_pedestre | 0.70 | provável | R037 |
| 11 | pedestre_fator_dominante | 0.60 | provável | R007 |
| 12 | travessia_demanda_alta | 0.55 | possível | R024 |
| 13 | congestao_significativa | 0.35 | baixa confiança | R002 |
| 14 | risco_pedestre_elevado | 0.35 | baixa confiança | R023 |
| 15 | acidentabilidade_por_congestao | 0.25 | baixa confiança | R038 |

## 5. Recomendações priorizadas

| # | Prioridade | Medida | Custo | Prazo | Eficácia | Score | Origem |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | alta | Travessia semaforizada com tempo exclusivo de pedestre | médio | curto | 0.80 | 0.76 | conflito_pedestre_agudo |
| 2 | alta | Plano de segurança pedestre (BTM / Complete Streets) | médio | médio | 0.80 | 0.72 | prioridade_pedestre_alta |
| 3 | alta | Aumentar o ciclo para o valor otimizado de Webster | baixo | curto | 0.75 | 0.71 | ciclo_subdimensionado |
| 4 | alta | Ampliar tempo de verde para pedestres (LTSC) | baixo | curto | 0.75 | 0.71 | verde_pedestre_insuficiente |
| 5 | alta | Instalar ilha de refúgio | médio | médio | 0.75 | 0.71 | travessia_longa_sem_refugio |
| 6 | alta | Redução de velocidade regulamentada e travessias protegidas | médio | curto | 0.75 | 0.71 | velocidade_incompativel_pedestres |
| 7 | alta | Instalar controle semafórico para pedestres | médio | médio | 0.75 | 0.68 | travessia_semaforizada_necessaria |
| 8 | alta | Instalar ilha de refúgio para reduzir distância de travessia | médio | médio | 0.70 | 0.67 | verde_pedestre_insuficiente |
| 9 | alta | Refúgio central e ampliação das calçadas | médio | médio | 0.70 | 0.67 | conflito_pedestre_agudo |
| 10 | media | Travessias elevadas e refúgios | médio | médio | 0.70 | 0.49 | risco_velocidade_pedestre |
| 11 | media | Remover obstruções visuais (vegetação, mobiliário) | baixo | curto | 0.55 | 0.45 | visibilidade_deficiente |
| 12 | media | Monitoramento contínuo e reavaliação do plano semafórico | baixo | curto | 0.60 | 0.42 | nivel_servicio_degradado |

## 6. Cadeia de raciocínio (explicabilidade)

```text
ciclo_subdimensionado (confiança 0.95)
  [R010] se ciclo_atual_s = 80 e grau_saturacao = 0.857 -> ciclo_subdimensionado (CF regra 0.95 x antecedente 1.00 = 0.95; acumulado 0.95)  fonte: Webster (1958)
verde_pedestre_insuficiente (confiança 0.95)
  [R012] se deficit_verde_pedestre_s = 8.8 e volume_pedestres_peds_h = 250 -> verde_pedestre_insuficiente (CF regra 0.95 x antecedente 1.00 = 0.95; acumulado 0.95)  fonte: HCM 6th ed., cap. 23
conflito_pedestre_agudo (confiança 0.95)
  [R020] se volume_pedestres_peds_h = 250 e acidentes_com_pedestre = 6 -> conflito_pedestre_agudo (CF regra 0.95 x antecedente 1.00 = 0.95; acumulado 0.95)  fonte: ITE Traffic Engineering Handbook
travessia_longa_sem_refugio (confiança 0.95)
  [R021] se largura_travessia_m = 25 e verde_pedestre_necessario_s = 23.8 -> travessia_longa_sem_refugio (CF regra 0.95 x antecedente 1.00 = 0.95; acumulado 0.95)  fonte: HCM 6th ed., cap. 23
velocidade_incompativel_pedestres (confiança 0.95)
  [R032] se velocidade_nominal_kmh = 70 e volume_pedestres_peds_h = 250 -> velocidade_incompativel_pedestres (CF regra 0.95 x antecedente 1.00 = 0.95; acumulado 0.95)  fonte: ITE Traffic Engineering Handbook
prioridade_pedestre_alta (confiança 0.90)
  [R022] se conflito_pedestre_agudo = 0.95 e verde_pedestre_insuficiente = 0.95 -> prioridade_pedestre_alta (CF regra 0.95 x antecedente 0.95 = 0.90; acumulado 0.90)  fonte: meta-inferencia
travessia_semaforizada_necessaria (confiança 0.90)
  [R025] se conflito_pedestre_agudo = 0.95 e tipo_via = arterial -> travessia_semaforizada_necessaria (CF regra 0.95 x antecedente 0.95 = 0.90; acumulado 0.90)  fonte: meta-inferencia
visibilidade_deficiente (confiança 0.83)
  [R034] se visibilidade_boa = nao -> visibilidade_deficiente (CF regra 0.83 x antecedente 1.00 = 0.83; acumulado 0.83)  fonte: Manual Brasileiro de Sinalizacao
nivel_servicio_degradado (confiança 0.70)
  [R046] se los_semaforica = E -> nivel_servicio_degradado (CF regra 0.70 x antecedente 1.00 = 0.70; acumulado 0.70)  fonte: HCM 6th ed., Exhibit 19-3
risco_velocidade_pedestre (confiança 0.70)
  [R037] se velocidade_nominal_kmh = 70 e acidentes_com_pedestre = 6 -> risco_velocidade_pedestre (CF regra 0.70 x antecedente 1.00 = 0.70; acumulado 0.70)  fonte: OMS / IT
pedestre_fator_dominante (confiança 0.60)
  [R007] se participacao_pedestre_acidentes = 0.667 e acidentes_5anos = 9 -> pedestre_fator_dominante (CF regra 0.60 x antecedente 1.00 = 0.60; acumulado 0.60)  fonte: ITE Traffic Engineering Handbook
travessia_demanda_alta (confiança 0.55)
  [R024] se volume_pedestres_peds_h = 250 e largura_travessia_m = 25 -> travessia_demanda_alta (CF regra 0.55 x antecedente 1.00 = 0.55; acumulado 0.55)  fonte: Manual de desenho urbano
congestao_significativa (confiança 0.35)
  [R002] se grau_saturacao = 0.857 e delay_medio_s = 60 -> congestao_significativa (CF regra 0.35 x antecedente 1.00 = 0.35; acumulado 0.35)  fonte: HCM 6th ed., cap. 19 (LOS D/E)
risco_pedestre_elevado (confiança 0.35)
  [R023] se acidentes_com_pedestre = 6 -> risco_pedestre_elevado (CF regra 0.35 x antecedente 1.00 = 0.35; acumulado 0.35)  fonte: Manual Brasileiro de Sinalizacao
acidentabilidade_por_congestao (confiança 0.25)
  [R038] se acidentes_5anos = 9 e fila_max_m = 90 -> acidentabilidade_por_congestao (CF regra 0.25 x antecedente 1.00 = 0.25; acumulado 0.25)  fonte: Studies on congestion-related crashes
```

## 7. Métricas da inferência

- Regras disparadas: 15
- Ciclos do motor até o ponto fixo: 2
- Diagnósticos adotados (CF ≥ 0.5): 12
