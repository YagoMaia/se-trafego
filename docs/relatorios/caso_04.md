# SE-TRAFEGO — Diagnóstico: Caso 04 - Intersecao ociosa

## 1. Resumo executivo

- Regras avaliadas sobre 22 fatos observados.
- 3 diagnóstico(s) confirmado(s) (CF ≥ 0.5).
- 4 medida(s) sugerida(s), ordenadas por prioridade.

## 2. Fatos de entrada

| Atributo | Valor | Fonte |
| --- | --- | --- |
| acidentes_5anos | 1 | informado pelo usuário |
| acidentes_com_pedestre | 0 | informado pelo usuário |
| capacidade_veh_h | 800 | informado pelo usuário |
| ciclo_atual_s | 90 | informado pelo usuário |
| delay_medio_s | 15 | informado pelo usuário |
| desfase_s | 0 | informado pelo usuário |
| equipamentos_sensibles | não | informado pelo usuário |
| fila_max_m | 20 | informado pelo usuário |
| iluminacao_noturna | sim | informado pelo usuário |
| largura_travessia_m | 8 | informado pelo usuário |
| n_faixas | 2 | informado pelo usuário |
| n_fases | 3 | informado pelo usuário |
| sinalizacao_adequada | sim | informado pelo usuário |
| tem_semaforo | sim | informado pelo usuário |
| tempo_perdas_s | 6 | informado pelo usuário |
| tipo_via | local | informado pelo usuário |
| velocidade_nominal_kmh | 40 | informado pelo usuário |
| verde_principal_s | 25 | informado pelo usuário |
| visibilidade_boa | sim | informado pelo usuário |
| volume_pedestres_peds_h | 30 | informado pelo usuário |
| volume_veiculos_veh_h | 200 | informado pelo usuário |
| zoneamento | residencial | informado pelo usuário |

## 3. Fatos derivados (meta-inferência numérica)

| Fato calculado | Valor |
| --- | --- |
| grau_saturacao | 0.25 |
| ciclo_webster_s | 29.3 |
| excesso_ciclo_s | 60.7 |
| verde_pedestre_necessario_s | 9.7 |
| deficit_verde_pedestre_s | 0 |
| los_semaforica | B |
| participacao_pedestre_acidentes | 0 |

## 4. Diagnósticos

| # | Diagnóstico | Confiança | Leitura | Regras que contribuíram |
| --- | --- | --- | --- | --- |
| 1 | ciclo_excessivo | 0.95 | muito provável | R011 |
| 2 | ociosidade_semaforica | 0.83 | muito provável | R005 |
| 3 | timing_desajustado | 0.56 | possível | R017 |

## 5. Recomendações priorizadas

| # | Prioridade | Medida | Custo | Prazo | Eficácia | Score | Origem |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | alta | Reduzir ciclo e reequilibrar verdes | baixo | curto | 0.70 | 0.67 | ciclo_excessivo |
| 2 | media | Reduzir ciclo ou passar a controle não semaforizado | baixo | curto | 0.70 | 0.58 | ociosidade_semaforica |
| 3 | media | Instalar detecção por laço/vidéo para ciclo demandado | médio | médio | 0.65 | 0.54 | ociosidade_semaforica |
| 4 | baixa | Passar a ciclo demandado (actuated) | médio | médio | 0.60 | 0.33 | timing_desajustado |

## 6. Cadeia de raciocínio (explicabilidade)

```text
ciclo_excessivo (confiança 0.95)
  [R011] se excesso_ciclo_s = 60.7 e grau_saturacao = 0.25 -> ciclo_excessivo (CF regra 0.95 x antecedente 1.00 = 0.95; acumulado 0.95)  fonte: Webster (1958)
ociosidade_semaforica (confiança 0.83)
  [R005] se grau_saturacao = 0.25 e fila_max_m = 20 -> ociosidade_semaforica (CF regra 0.83 x antecedente 1.00 = 0.83; acumulado 0.83)  fonte: HCM 6th ed., cap. 19 (LOS A)
timing_desajustado (confiança 0.56)
  [R017] se ociosidade_semaforica = 0.825 e ciclo_atual_s = 90 -> timing_desajustado (CF regra 0.68 x antecedente 0.83 = 0.56; acumulado 0.56)  fonte: meta-inferencia (Webster)
```

## 7. Métricas da inferência

- Regras disparadas: 3
- Ciclos do motor até o ponto fixo: 2
- Diagnósticos adotados (CF ≥ 0.5): 3
