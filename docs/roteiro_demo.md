# Roteiro da demonstração (15 minutos)

Três interseções de perfis opostos mostram que o sistema não é uma calculadora:
diagnostica diferente, prescreve diferente e explica por quê.

Antes de começar:

```bash
uv sync
uv run setrafego ingestar --csv data/regras_experto.csv --out src/setrafego/knowledge/rules.json
uv run setrafego calibrar
```

---

## 1. Aquisição do conhecimento (2 min)

Mostrar `data/regras_experto.csv` — uma linha por regra, preenchida por engenheiro,
sem código:

```
R012,timing,deficit_verde_pedestre_s > 5; volume_pedestres_peds_h >= 50,,verde_pedestre_insuficiente,0.70,"HCM 6th ed., cap. 23"
```

**Ponto a destacar:** o especialista não programa. O comando `ingestar` materializa
a planilha em `rules.json`. Isso é engenharia de conhecimento, não implementação.

## 2. Consistência da base (2 min)

```bash
uv run setrafego auditar --out docs/auditoria_base.txt
```

38 regras, zero problemas bloqueantes. Explicar o que a auditoria procura:
IDs duplicados, CF inválido, condição sobre atributo inexistente, regras
redundantes, contradições, conclusões sem medida.

**Ponto a destacar:** um SE sem auditoria da base é uma caixa negra com regras
que ninguém verificou.

## 3. Demo dos três perfis (6 min)

```bash
uv run python scripts/demo.py
```

| Caso | Perfil | Diagnóstico dominante | Prescrição principal |
|---|---|---|---|
| `caso_01` | arterial saturada, v/c 1.06, LOS F | `congestao_critica` (0.95) | reprogramar plano semafórico + black spot plan |
| `caso_03` | travessia de 25 m, 250 pedestres/h | `verde_pedestre_insuficiente` (0.95) | LTSC + ilha de refúgio |
| `caso_04` | v/c 0.25, ciclo 90 s | `ciclo_excessivo` (0.95) | reduzir ciclo ou sair do controle semafórico |

Interessante: o mesmo sistema receita medidas opostas para casos diferentes. Na
interseção ociosa, a recomendação é **desligar** o semáforo; na saturada, é
reprogramá-lo. Isso vem da base de regras, não de um parâmetro ajustado.

## 4. Explicabilidade (3 min)

```bash
uv run setrafego diagnostico --caso data/casos/caso_01.json --explicar
```

Ler uma linha da cadeia em sala:

```text
  [R001] se grau_saturacao = 1.056 e delay_medio_s = 95.0
      -> congestao_critica
      (CF regra 0.85 x antecedente 1.00 = 0.85; acumulado 0.95)
      fonte: HCM 6th ed., cap. 19 (LOS F)
```

**Ponto a destacar:** um modelo de aprendizado diria "congestão" e não explicaria
por quê. Aqui cada conclusão tem trilha auditável até uma fonte normativa.

## 5. Incerteza e calibração (2 min)

```bash
uv run setrafego calibrar
```

- R013 (`falta_coordenacao`): 0.50 → 0.17. Dois vereditos "contradiz" derrubaram a
  regra abaixo do limiar de relevância (0.2). O sistema deixou de diagnosticar
  falta de coordenação em interseções isoladas.
- R020 (`conflito_pedestre_agudo`): 0.80 → 0.95, confirmada em dois casos.

Explicar a fórmula e por que o teto é 0.95 e não 1.0: especialista humano não
afirma certeza absoluta.

## 6. Validação (2 min)

```bash
uv run setrafego validar
uv run pytest
```

18 de 18 diagnósticos esperados pelo especialista recuperados (precisão 1.00) e
63 testes unitários.

---

## Perguntas prováveis do professor

**"Por que não uma rede neural?"**
Porque o domínio tem conhecimento normativo explícito e a decisão precisa ser
justificável: uma medida de engenharia envolve dinheiro público. O SE dá
transparência; um modelo de caixa negra, não.

**"Qual é a estratégia de resolução de conflitos?"**
Não é "a regra com maior CF vence": todas as regras aplicáveis contribuem e os
CFs são combinados pela fórmula de MYCIN. Convergência aumenta confiança,
divergência a reduz.

**"E se duas regras concluem coisas opostas?"**
A auditoria detecta regras com as mesmas condições e conclusões diferentes antes
de qualquer inferência.

**"Como o sistema termina?"**
O encadeamento para frente roda até o ponto fixo (nenhuma regra nova dispara),
com limite de 20 ciclos. Nenhuma regra é reavalida duas vezes.

**"Os dados são reais?"**
A geometria do caso 05 vem do OpenStreetMap via Overpass. Volumetria, fila,
atraso e acidentes são de planilha de campo modelo e estão marcados como
ilustrativos no arquivo e no relatório.
