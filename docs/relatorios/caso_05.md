# SE-TRAFEGO — Diagnóstico: Av. exemplo - entrada norte

## 1. Resumo executivo

- Regras avaliadas sobre 22 fatos observados.
- 19 diagnóstico(s) confirmado(s) (CF ≥ 0.5).
- 12 medida(s) sugerida(s), ordenadas por prioridade.

## 2. Fatos de entrada

| Atributo | Valor | Fonte |
| --- | --- | --- |
| acidentes_5anos | 11 | Boletim de acidentes 2021-2025 |
| acidentes_com_pedestre | 5 | Boletim de acidentes 2021-2025 |
| capacidade_veh_h | 1700 | Estimativa HCM 6th ed., Exhibit 19-3 |
| ciclo_atual_s | 95 | Programador do controlador semafórico |
| delay_medio_s | 88 | Média por veículo, amostra de 120 veículos |
| desfase_s | 15 | Coordenação com a interseção de referência |
| equipamentos_sensibles | sim | Escola a 220 m da interseção |
| fila_max_m | 140 | Vídeo da hora de ponta |
| iluminacao_noturna | não | Sem luminária no cruzamento |
| largura_travessia_m | 20 | Medida topográfica |
| n_faixas | 3 | OpenStreetMap (Overpass) |
| n_fases | 4 | Plano semafórico da secretaria de transportes |
| sinalizacao_adequada | não | Marcação desgastada na travessia |
| tem_semaforo | sim | OpenStreetMap (Overpass) |
| tempo_perdas_s | 11 | Medida de campo: 2 travessias + 2 partidas |
| tipo_via | arterial | OpenStreetMap (Overpass) |
| velocidade_nominal_kmh | 50 | OpenStreetMap (Overpass) |
| verde_principal_s | 32 | Programador do controlador semafórico |
| visibilidade_boa | não | Vegetação obstrui a abordagem norte |
| volume_pedestres_peds_h | 210 | Contagem na travessia crítica |
| volume_veiculos_veh_h | 1850 | Contagem manual, 17/09/2026, 18h-19h |
| zoneamento | residencial | Vistoria local |

## 3. Fatos derivados (meta-inferência numérica)

| Fato calculado | Valor |
| --- | --- |
| grau_saturacao | 1.088 |
| ciclo_webster_s | 180 |
| excesso_ciclo_s | -85 |
| verde_pedestre_necessario_s | 19.7 |
| deficit_verde_pedestre_s | 0 |
| los_semaforica | F |
| participacao_pedestre_acidentes | 0.455 |

## 4. Diagnósticos

| # | Diagnóstico | Confiança | Leitura | Regras que contribuíram |
| --- | --- | --- | --- | --- |
| 1 | congestao_critica | 0.85 | muito provável | R001 |
| 2 | ponto_critico_acidentes | 0.85 | muito provável | R030 |
| 3 | conflito_pedestre_agudo | 0.80 | muito provável | R020 |
| 4 | excesso_velocidade_residencial | 0.75 | provável | R031 |
| 5 | zona_sensivel_velocidade | 0.75 | provável | R036 |
| 6 | congestao_significativa | 0.70 | provável | R002 |
| 7 | nivel_servicio_degradado | 0.70 | provável | R046 |
| 8 | risco_pedestre_elevado | 0.70 | provável | R023 |
| 9 | calming_necessario | 0.60 | provável | R044 |
| 10 | fila_excessiva | 0.60 | provável | R004 |
| 11 | pedestre_fator_dominante | 0.60 | provável | R007 |
| 12 | sinalizacao_deficiente | 0.60 | provável | R033 |
| 13 | demanda_acima_via_arterial | 0.59 | possível | R043 |
| 14 | travessia_semaforizada_necessaria | 0.56 | possível | R025 |
| 15 | demanda_alta_concentrada | 0.55 | possível | R006 |
| 16 | travessia_demanda_alta | 0.55 | possível | R024 |
| 17 | visibilidade_deficiente | 0.55 | possível | R034 |
| 18 | iluminacao_insuficiente | 0.55 | possível | R035 |
| 19 | acidentabilidade_por_congestao | 0.50 | possível | R038 |

## 5. Recomendações priorizadas

| # | Prioridade | Medida | Custo | Prazo | Eficácia | Score | Origem |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | alta | Reprogramar o plano semafórico (ciclo Webster + repartição de verde) | baixo | curto | 0.80 | 0.68 | congestao_critica |
| 2 | alta | Diagnóstico de black spot e medidas de calming | médio | médio | 0.80 | 0.68 | ponto_critico_acidentes |
| 3 | alta | Travessia semaforizada com tempo exclusivo de pedestre | médio | curto | 0.80 | 0.64 | conflito_pedestre_agudo |
| 4 | alta | Lombadas e chicane (traffic calming) | médio | médio | 0.80 | 0.60 | excesso_velocidade_residencial |
| 5 | media | Zona 30 km/h com medidas de acalmamento | médio | curto | 0.75 | 0.56 | zona_sensivel_velocidade |
| 6 | media | Refúgio central e ampliação das calçadas | médio | médio | 0.70 | 0.56 | conflito_pedestre_agudo |
| 7 | media | Ampliar faixa de divergência na abordagem crítica | médio | médio | 0.65 | 0.55 | congestao_critica |
| 8 | media | Redução da velocidade regulamentada para 30 km/h | baixo | curto | 0.70 | 0.53 | excesso_velocidade_residencial |
| 9 | media | Implantar fase de liberação de fila (overlap) | baixo | curto | 0.60 | 0.51 | congestao_critica |
| 10 | media | Auditoria de sinalização e visibilidade | baixo | curto | 0.60 | 0.51 | ponto_critico_acidentes |
| 11 | media | Programa de traffic calming (lombadas, chicanes, zona 30) | médio | médio | 0.85 | 0.51 | calming_necessario |
| 12 | media | Coordenação semafórica com interseções vizinhas | médio | médio | 0.70 | 0.49 | congestao_significativa |

## 6. Cadeia de raciocínio (explicabilidade)

```text
congestao_critica (confiança 0.85)
  [R001] se grau_saturacao = 1.088 e delay_medio_s = 88 -> congestao_critica (CF regra 0.85 x antecedente 1.00 = 0.85; acumulado 0.85)  fonte: HCM 6th ed., cap. 19 (LOS F)
ponto_critico_acidentes (confiança 0.85)
  [R030] se acidentes_5anos = 11 -> ponto_critico_acidentes (CF regra 0.85 x antecedente 1.00 = 0.85; acumulado 0.85)  fonte: ITE Traffic Engineering Handbook
conflito_pedestre_agudo (confiança 0.80)
  [R020] se volume_pedestres_peds_h = 210 e acidentes_com_pedestre = 5 -> conflito_pedestre_agudo (CF regra 0.80 x antecedente 1.00 = 0.80; acumulado 0.80)  fonte: ITE Traffic Engineering Handbook
excesso_velocidade_residencial (confiança 0.75)
  [R031] se zoneamento = residencial e velocidade_nominal_kmh = 50 e acidentes_5anos = 11 -> excesso_velocidade_residencial (CF regra 0.75 x antecedente 1.00 = 0.75; acumulado 0.75)  fonte: Critérios de traffic calming (NHTSA)
zona_sensivel_velocidade (confiança 0.75)
  [R036] se equipamentos_sensibles = sim e velocidade_nominal_kmh = 50 -> zona_sensivel_velocidade (CF regra 0.75 x antecedente 1.00 = 0.75; acumulado 0.75)  fonte: MANUAL CONTRA - escolas e hospitais
congestao_significativa (confiança 0.70)
  [R002] se grau_saturacao = 1.088 e delay_medio_s = 88 -> congestao_significativa (CF regra 0.70 x antecedente 1.00 = 0.70; acumulado 0.70)  fonte: HCM 6th ed., cap. 19 (LOS D/E)
nivel_servicio_degradado (confiança 0.70)
  [R046] se los_semaforica = F -> nivel_servicio_degradado (CF regra 0.70 x antecedente 1.00 = 0.70; acumulado 0.70)  fonte: HCM 6th ed., Exhibit 19-3
risco_pedestre_elevado (confiança 0.70)
  [R023] se acidentes_com_pedestre = 5 -> risco_pedestre_elevado (CF regra 0.70 x antecedente 1.00 = 0.70; acumulado 0.70)  fonte: Manual Brasileiro de Sinalizacao
calming_necessario (confiança 0.60)
  [R044] se excesso_velocidade_residencial = 0.75 e ponto_critico_acidentes = 0.85 -> calming_necessario (CF regra 0.80 x antecedente 0.75 = 0.60; acumulado 0.60)  fonte: meta-inferencia
fila_excessiva (confiança 0.60)
  [R004] se fila_max_m = 140 -> fila_excessiva (CF regra 0.60 x antecedente 1.00 = 0.60; acumulado 0.60)  fonte: ITE Traffic Engineering Handbook
pedestre_fator_dominante (confiança 0.60)
  [R007] se participacao_pedestre_acidentes = 0.455 e acidentes_5anos = 11 -> pedestre_fator_dominante (CF regra 0.60 x antecedente 1.00 = 0.60; acumulado 0.60)  fonte: ITE Traffic Engineering Handbook
sinalizacao_deficiente (confiança 0.60)
  [R033] se sinalizacao_adequada = nao -> sinalizacao_deficiente (CF regra 0.60 x antecedente 1.00 = 0.60; acumulado 0.60)  fonte: Manual Brasileiro de Sinalizacao
demanda_acima_via_arterial (confiança 0.59)
  [R043] se congestao_critica = 0.85 e tipo_via = arterial -> demanda_acima_via_arterial (CF regra 0.70 x antecedente 0.85 = 0.59; acumulado 0.59)  fonte: meta-inferencia
travessia_semaforizada_necessaria (confiança 0.56)
  [R025] se conflito_pedestre_agudo = 0.8 e tipo_via = arterial -> travessia_semaforizada_necessaria (CF regra 0.70 x antecedente 0.80 = 0.56; acumulado 0.56)  fonte: meta-inferencia
demanda_alta_concentrada (confiança 0.55)
  [R006] se volume_veiculos_veh_h = 1850 e grau_saturacao = 1.088 -> demanda_alta_concentrada (CF regra 0.55 x antecedente 1.00 = 0.55; acumulado 0.55)  fonte: Manual de Engenharia de Trafego (CGU)
travessia_demanda_alta (confiança 0.55)
  [R024] se volume_pedestres_peds_h = 210 e largura_travessia_m = 20 -> travessia_demanda_alta (CF regra 0.55 x antecedente 1.00 = 0.55; acumulado 0.55)  fonte: Manual de desenho urbano
visibilidade_deficiente (confiança 0.55)
  [R034] se visibilidade_boa = nao -> visibilidade_deficiente (CF regra 0.55 x antecedente 1.00 = 0.55; acumulado 0.55)  fonte: Manual Brasileiro de Sinalizacao
iluminacao_insuficiente (confiança 0.55)
  [R035] se iluminacao_noturna = nao e acidentes_5anos = 11 -> iluminacao_insuficiente (CF regra 0.55 x antecedente 1.00 = 0.55; acumulado 0.55)  fonte: ITE Traffic Engineering Handbook
acidentabilidade_por_congestao (confiança 0.50)
  [R038] se acidentes_5anos = 11 e fila_max_m = 140 -> acidentabilidade_por_congestao (CF regra 0.50 x antecedente 1.00 = 0.50; acumulado 0.50)  fonte: Studies on congestion-related crashes
```

## 7. Métricas da inferência

- Regras disparadas: 19
- Ciclos do motor até o ponto fixo: 2
- Diagnósticos adotados (CF ≥ 0.5): 19
