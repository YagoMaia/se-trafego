# SE-TRAFEGO — Diagnóstico: Caso 01 - Intersecao arterial saturada

## 1. Resumo executivo

- Regras avaliadas sobre 22 fatos observados.
- 15 diagnóstico(s) confirmado(s) (CF ≥ 0.5).
- 12 medida(s) sugerida(s), ordenadas por prioridade.

## 2. Fatos de entrada

| Atributo | Valor | Fonte |
| --- | --- | --- |
| acidentes_5anos | 12 | informado pelo usuário |
| acidentes_com_pedestre | 4 | informado pelo usuário |
| capacidade_veh_h | 1800 | informado pelo usuário |
| ciclo_atual_s | 90 | informado pelo usuário |
| delay_medio_s | 95 | informado pelo usuário |
| desfase_s | 0 | informado pelo usuário |
| equipamentos_sensibles | sim | informado pelo usuário |
| fila_max_m | 160 | informado pelo usuário |
| iluminacao_noturna | sim | informado pelo usuário |
| largura_travessia_m | 22 | informado pelo usuário |
| n_faixas | 2 | informado pelo usuário |
| n_fases | 4 | informado pelo usuário |
| sinalizacao_adequada | não | informado pelo usuário |
| tem_semaforo | sim | informado pelo usuário |
| tempo_perdas_s | 12 | informado pelo usuário |
| tipo_via | arterial | informado pelo usuário |
| velocidade_nominal_kmh | 60 | informado pelo usuário |
| verde_principal_s | 30 | informado pelo usuário |
| visibilidade_boa | sim | informado pelo usuário |
| volume_pedestres_peds_h | 180 | informado pelo usuário |
| volume_veiculos_veh_h | 1900 | informado pelo usuário |
| zoneamento | misto | informado pelo usuário |

## 3. Fatos derivados (meta-inferência numérica)

| Fato calculado | Valor |
| --- | --- |
| grau_saturacao | 1.056 |
| ciclo_webster_s | 180 |
| excesso_ciclo_s | -90 |
| verde_pedestre_necessario_s | 21.3 |
| deficit_verde_pedestre_s | 0 |
| los_semaforica | F |
| participacao_pedestre_acidentes | 0.333 |

## 4. Diagnósticos

| # | Diagnóstico | Confiança | Leitura | Regras que contribuíram |
| --- | --- | --- | --- | --- |
| 1 | congestao_critica | 0.95 | muito provável | R001 |
| 2 | capacidade_esgotada | 0.95 | muito provável | R003 |
| 3 | conflito_pedestre_agudo | 0.95 | muito provável | R020 |
| 4 | ponto_critico_acidentes | 0.95 | muito provável | R030 |
| 5 | velocidade_incompativel_pedestres | 0.95 | muito provável | R032 |
| 6 | sinalizacao_deficiente | 0.95 | muito provável | R033 |
| 7 | travessia_semaforizada_necessaria | 0.90 | muito provável | R025 |
| 8 | fila_excessiva | 0.90 | muito provável | R004 |
| 9 | zona_sensivel_velocidade | 0.75 | provável | R036 |
| 10 | nivel_servicio_degradado | 0.70 | provável | R046 |
| 11 | risco_velocidade_pedestre | 0.70 | provável | R037 |
| 12 | demanda_acima_via_arterial | 0.66 | provável | R043 |
| 13 | pedestre_fator_dominante | 0.60 | provável | R007 |
| 14 | demanda_alta_concentrada | 0.55 | possível | R006 |
| 15 | travessia_demanda_alta | 0.55 | possível | R024 |
| 16 | congestao_significativa | 0.35 | baixa confiança | R002 |
| 17 | acidentabilidade_por_congestao | 0.25 | baixa confiança | R038 |

## 5. Recomendações priorizadas

| # | Prioridade | Medida | Custo | Prazo | Eficácia | Score | Origem |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | alta | Reprogramar o plano semafórico (ciclo Webster + repartição de verde) | baixo | curto | 0.80 | 0.76 | congestao_critica |
| 2 | alta | Travessia semaforizada com tempo exclusivo de pedestre | médio | curto | 0.80 | 0.76 | conflito_pedestre_agudo |
| 3 | alta | Diagnóstico de black spot e medidas de calming | médio | médio | 0.80 | 0.76 | ponto_critico_acidentes |
| 4 | alta | Redução de velocidade regulamentada e travessias protegidas | médio | curto | 0.75 | 0.71 | velocidade_incompativel_pedestres |
| 5 | alta | Instalar controle semafórico para pedestres | médio | médio | 0.75 | 0.68 | travessia_semaforizada_necessaria |
| 6 | alta | Estudo de reconfiguração da interseção (raio de curva, faixas, ilhas) | médio | médio | 0.70 | 0.67 | capacidade_esgotada |
| 7 | alta | Refúgio central e ampliação das calçadas | médio | médio | 0.70 | 0.67 | conflito_pedestre_agudo |
| 8 | alta | Ampliar faixa de divergência na abordagem crítica | médio | médio | 0.65 | 0.62 | congestao_critica |
| 9 | media | Implantar fase de liberação de fila (overlap) | baixo | curto | 0.60 | 0.57 | congestao_critica |
| 10 | media | Auditoria de sinalização e visibilidade | baixo | curto | 0.60 | 0.57 | ponto_critico_acidentes |
| 11 | media | Revisão da sinalização vertical e horizontal | baixo | curto | 0.60 | 0.57 | sinalizacao_deficiente |
| 12 | media | Zona 30 km/h com medidas de acalmamento | médio | curto | 0.75 | 0.56 | zona_sensivel_velocidade |

## 6. Cadeia de raciocínio (explicabilidade)

```text
congestao_critica (confiança 0.95)
  [R001] se grau_saturacao = 1.056 e delay_medio_s = 95 -> congestao_critica (CF regra 0.95 x antecedente 1.00 = 0.95; acumulado 0.95)  fonte: HCM 6th ed., cap. 19 (LOS F)
capacidade_esgotada (confiança 0.95)
  [R003] se grau_saturacao = 1.056 e fila_max_m = 160 -> capacidade_esgotada (CF regra 0.95 x antecedente 1.00 = 0.95; acumulado 0.95)  fonte: HCM 6th ed., cap. 19
conflito_pedestre_agudo (confiança 0.95)
  [R020] se volume_pedestres_peds_h = 180 e acidentes_com_pedestre = 4 -> conflito_pedestre_agudo (CF regra 0.95 x antecedente 1.00 = 0.95; acumulado 0.95)  fonte: ITE Traffic Engineering Handbook
ponto_critico_acidentes (confiança 0.95)
  [R030] se acidentes_5anos = 12 -> ponto_critico_acidentes (CF regra 0.95 x antecedente 1.00 = 0.95; acumulado 0.95)  fonte: ITE Traffic Engineering Handbook
velocidade_incompativel_pedestres (confiança 0.95)
  [R032] se velocidade_nominal_kmh = 60 e volume_pedestres_peds_h = 180 -> velocidade_incompativel_pedestres (CF regra 0.95 x antecedente 1.00 = 0.95; acumulado 0.95)  fonte: ITE Traffic Engineering Handbook
sinalizacao_deficiente (confiança 0.95)
  [R033] se sinalizacao_adequada = nao -> sinalizacao_deficiente (CF regra 0.95 x antecedente 1.00 = 0.95; acumulado 0.95)  fonte: Manual Brasileiro de Sinalizacao
travessia_semaforizada_necessaria (confiança 0.90)
  [R025] se conflito_pedestre_agudo = 0.95 e tipo_via = arterial -> travessia_semaforizada_necessaria (CF regra 0.95 x antecedente 0.95 = 0.90; acumulado 0.90)  fonte: meta-inferencia
fila_excessiva (confiança 0.90)
  [R004] se fila_max_m = 160 -> fila_excessiva (CF regra 0.90 x antecedente 1.00 = 0.90; acumulado 0.90)  fonte: ITE Traffic Engineering Handbook
zona_sensivel_velocidade (confiança 0.75)
  [R036] se equipamentos_sensibles = sim e velocidade_nominal_kmh = 60 -> zona_sensivel_velocidade (CF regra 0.75 x antecedente 1.00 = 0.75; acumulado 0.75)  fonte: MANUAL CONTRA - escolas e hospitais
nivel_servicio_degradado (confiança 0.70)
  [R046] se los_semaforica = F -> nivel_servicio_degradado (CF regra 0.70 x antecedente 1.00 = 0.70; acumulado 0.70)  fonte: HCM 6th ed., Exhibit 19-3
risco_velocidade_pedestre (confiança 0.70)
  [R037] se velocidade_nominal_kmh = 60 e acidentes_com_pedestre = 4 -> risco_velocidade_pedestre (CF regra 0.70 x antecedente 1.00 = 0.70; acumulado 0.70)  fonte: OMS / IT
demanda_acima_via_arterial (confiança 0.66)
  [R043] se congestao_critica = 0.95 e tipo_via = arterial -> demanda_acima_via_arterial (CF regra 0.70 x antecedente 0.95 = 0.66; acumulado 0.66)  fonte: meta-inferencia
pedestre_fator_dominante (confiança 0.60)
  [R007] se participacao_pedestre_acidentes = 0.333 e acidentes_5anos = 12 -> pedestre_fator_dominante (CF regra 0.60 x antecedente 1.00 = 0.60; acumulado 0.60)  fonte: ITE Traffic Engineering Handbook
demanda_alta_concentrada (confiança 0.55)
  [R006] se volume_veiculos_veh_h = 1900 e grau_saturacao = 1.056 -> demanda_alta_concentrada (CF regra 0.55 x antecedente 1.00 = 0.55; acumulado 0.55)  fonte: Manual de Engenharia de Trafego (CGU)
travessia_demanda_alta (confiança 0.55)
  [R024] se volume_pedestres_peds_h = 180 e largura_travessia_m = 22 -> travessia_demanda_alta (CF regra 0.55 x antecedente 1.00 = 0.55; acumulado 0.55)  fonte: Manual de desenho urbano
congestao_significativa (confiança 0.35)
  [R002] se grau_saturacao = 1.056 e delay_medio_s = 95 -> congestao_significativa (CF regra 0.35 x antecedente 1.00 = 0.35; acumulado 0.35)  fonte: HCM 6th ed., cap. 19 (LOS D/E)
acidentabilidade_por_congestao (confiança 0.25)
  [R038] se acidentes_5anos = 12 e fila_max_m = 160 -> acidentabilidade_por_congestao (CF regra 0.25 x antecedente 1.00 = 0.25; acumulado 0.25)  fonte: Studies on congestion-related crashes
```

## 7. Métricas da inferência

- Regras disparadas: 17
- Ciclos do motor até o ponto fixo: 2
- Diagnósticos adotados (CF ≥ 0.5): 15
