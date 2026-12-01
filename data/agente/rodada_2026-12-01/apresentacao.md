# Rodada de conversas com o agente (2026-12-01)

Código `d0ff1e1` (main), LLM local Qwen3.6-35B-A3B (llama-server, RTX 5060), embeddings Qwen3-Embedding-0.6B na CPU.
Cada conversa é roteirizada: as mensagens do usuário e as verificações de cada turno foram escritas à mão antes de
rodar (`python -m gobr avaliar-memoria <casos.json> <saída>`). No modo `memoria`, o grafo e a conexão com o banco
são recriados a cada turno, então todo turno depois do 1º também testa a retomada da conversa.

## Resumo

| conjunto | conversas | verificações certas | rodada anterior (código `d45a838`) |
|---|---|---|---|
| Conversas de teste | 6 | 34/34 | 34/34 |
| Conversas de treino da memória | 10 | 85/87 | 85/87 |
| Conversas novas da memória | 7 | 52/54 | 52/54 |

As duas conversas com verificação errada são as mesmas da rodada anterior:

- `muda_criterio`: "o corte entre ativo e inativo passa a ser de 45 dias" mudou só a linha dos inativos; a dos
  ativos ficou em 30 dias. O intérprete tratou o corte como de um segmento só.
- `mudanca_global`, turno 1: o arquivo não passou no validador em 3 entregas (time não declarado, bloqueio
  inventado que deixava os ativos inalcançáveis, inativos sem regra); o agente mostra os erros que ficaram.
  O turno 2, "todos a cada 10 dias", passou em todas as verificações.

## Conversas de teste

Escritas antes da validação e nunca usadas para ajustar o código. Total: 34/34 verificações.

| caso | turnos | verificações certas | turnos todos certos | tipos | perguntas | maior prompt por turno (tokens) | s |
|---|---|---|---|---|---|---|---|
| troca_informal | 2 | 6/6 | 2/2 | inicial, alterar | 0 0 | 4867 5045 | 102 |
| bloqueio_pedido_de_outro_jeito | 2 | 7/7 | 2/2 | inicial, alterar | 0 1 | 4352 9420 | 67 |
| muda_so_o_criterio | 2 | 5/5 | 2/2 | inicial, alterar | 0 0 | 4277 4996 | 53 |
| pergunta_sem_interrogacao | 2 | 4/4 | 2/2 | inicial, duvida | 1 0 | 11713 1588 | 98 |
| tira_e_poe_de_volta | 3 | 9/9 | 3/3 | inicial, alterar, desfazer | 0 0 0 | 5715 5663 1028 | 74 |
| resposta_com_frequencia_do_grupo | 1 | 3/3 | 1/1 | inicial | 1 | 15839 | 127 |

### troca_informal

#### Turno 1 (inicial, 74 s, 4867 tokens no maior prompt)

**Usuário:** Frequentes: compra nos últimos 40 dias, 10 dias
Sumidos: sem compra há mais de 40 dias, 25 dias

**Agente:**

```gobr
version 1.0


time "televendas":
    vendedores todostelevendas ativados


parametros "Frequentes":
    do time("televendas")
    quando recencia de positivacao em 40 dias
    frequencia de 10 dias

parametros "Sumidos":
    do time("televendas")
    quando inatividade de 40 dias
    frequencia de 25 dias
```

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

**Verificações:**
- [x] Frequentes: {"dias": 10}
- [x] Sumidos: {"dias": 25}

#### Turno 2 (alterar, 28 s, 5045 tokens no maior prompt)

**Usuário:** bota os sumidos de 18 em 18

**Agente:**

```gobr
version 1.0


time "televendas":
    vendedores todostelevendas ativados


parametros "Frequentes":
    do time("televendas")
    quando recencia de positivacao em 40 dias
    frequencia de 10 dias

parametros "Sumidos":
    do time("televendas")
    quando inatividade de 40 dias
    frequencia de 18 dias
```

Mudança no pedido:
- de "Sumidos: sem compra há mais de 40 dias, 25 dias" para "Sumidos: sem compra há mais de 40 dias, 18 dias"

O que mudou no arquivo:
- "Sumidos" (parametros): saiu `frequencia de 25 dias`, entrou `frequencia de 18 dias`

**Verificações:**
- [x] Sumidos: {"dias": 18, "numero": 40}
- [x] Frequentes: {"dias": 10}
- [x] Frequentes intacta
- [x] sem o 25

### bloqueio_pedido_de_outro_jeito

#### Turno 1 (inicial, 23 s, 4352 tokens no maior prompt)

**Usuário:** Recorrentes: compra nos últimos 60 dias, 15 dias
Parados: sem compra há mais de 60 dias, 30 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Recorrentes":
    do time("televendas")
    quando recencia de positivacao em 60 dias
    frequencia de 15 dias

parametros "Parados":
    do time("televendas")
    quando fora da recencia de positivacao em 60 dias
    frequencia de 30 dias
```

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

**Verificações:**
- [x] Recorrentes: {"dias": 15}
- [x] Parados: {"dias": 30}

#### Turno 2 (alterar, 44 s, 9420 tokens no maior prompt)

**Usuário:** Quem está devendo não pode receber ligação.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Não agendar Filiais":
    do time("televendas")
    quando e o cliente filial
    nao agendar

parametros "Recorrentes":
    do time("televendas")
    quando recencia de positivacao em 60 dias
    frequencia de 15 dias

parametros "Parados":
    do time("televendas")
    quando fora da recencia de positivacao em 60 dias
    frequencia de 30 dias
```

Mudança no pedido:
- incluído: "Filiais: não agendar"

O que mudou no arquivo:
- "Não agendar Filiais" (parametros): incluída

Fidelias: o GoBR não tem cláusula para "compra" explícita, usa-se `recencia de positivacao` como proxy (padrão nos exemplos).
Premissa: "Filiais" refere-se ao atributo `e o cliente filial` (visto em regra_180).
Premissa: A ordem das regras garante que filiais sejam bloqueadas antes de qualquer agendamento.
Nota: "Parados" usa `fora da recencia` para capturar quem está há mais de 60 dias, conforme padrão do arquivo atual.

Pontos de atenção na modelagem:
- Lacuna do pedido sem resposta do usuário: "Filiais": quem são esses clientes (o critério)?

Perguntas feitas:
- Para escrever as regras sem chutar, faltam estes dados no pedido:
- "Filiais": quem são esses clientes (o critério)?
Responda numa mensagem só. -> Sem resposta do usuário: siga com a premissa mais provável e diga nas notas qual foi.

**Verificações:**
- [x] Recorrentes: {"dias": 15}
- [x] Parados: {"dias": 30}
- [x] Recorrentes intacta
- [x] Parados intacta
- [x] bloqueio que vale

### muda_so_o_criterio

#### Turno 1 (inicial, 26 s, 4277 tokens no maior prompt)

**Usuário:** Recorrentes: compra nos últimos 30 dias, 14 dias
Parados: sem compra há mais de 30 dias, 35 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Recorrentes":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 14 dias

parametros "Parados":
    do time("televendas")
    quando inatividade de 30 dias
    frequencia de 35 dias
```

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

**Verificações:**
- [x] Recorrentes: {"dias": 14}
- [x] Parados: {"dias": 35}

#### Turno 2 (alterar, 27 s, 4996 tokens no maior prompt)

**Usuário:** Considere parado só quem não compra há mais de 75 dias.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Recorrentes":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 14 dias

parametros "Parados":
    do time("televendas")
    quando inatividade de 75 dias
    frequencia de 35 dias
```

Mudança no pedido:
- de "Parados: sem compra há mais de 30 dias, 35 dias" para "Parados: sem compra há mais de 75 dias, 35 dias"

O que mudou no arquivo:
- "Parados" (parametros): saiu `inatividade de 30 dias`, entrou `inatividade de 75 dias`

**Verificações:**
- [x] Parados: {"dias": 35, "numero": 75}
- [x] Recorrentes: {"dias": 14}
- [x] Recorrentes intacta

### pergunta_sem_interrogacao

#### Turno 1 (inicial, 87 s, 11713 tokens no maior prompt)

**Usuário:** Recorrentes: compra nos últimos 45 dias, 12 dias
Parados: sem compra há mais de 45 dias, 33 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Recorrentes":
    do time("televendas")
    quando recencia de positivacao em 45 dias
    frequencia de 12 dias

parametros "Parados":
    do time("televendas")
    quando fora da recencia de positivacao em 45 dias
    frequencia de 33 dias
```

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

Perguntas feitas:
- O segmento "Parados" deve excluir clientes que nunca compraram (prospects)? O pedido define "Parados" apenas como "sem compra há mais de 45 dias", o que tecnicamente inclui prospects. Deseja que prospects sejam tratados à parte ou caem em "Parados"? -> Sem resposta do usuário: siga com a premissa mais provável e diga nas notas qual foi.

**Verificações:**
- [x] Recorrentes: {"dias": 12}
- [x] Parados: {"dias": 33}

#### Turno 2 (duvida, 10 s, 1588 tokens no maior prompt)

**Usuário:** Queria saber a frequência que ficou para os parados

**Agente:**

A frequência para o segmento "Parados" é de 33 dias.
Isso está definido na regra "Parados", que aplica "frequencia de 33 dias" a clientes sem compra há mais de 45 dias.
Não há alterações recentes nessa configuração.

**Verificações:**
- [x] arquivo do turno 1
- [x] resposta tem 33

### tira_e_poe_de_volta

#### Turno 1 (inicial, 42 s, 5715 tokens no maior prompt)

**Usuário:** Novos: clientes com ciclo de vida prospect, 5 dias
Recorrentes: compra nos últimos 90 dias, 20 dias
Restantes: 45 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Novos":
    do time("televendas")
    quando no ciclo de vida prospect com a empresa
    frequencia de 5 dias

parametros "Recorrentes":
    do time("televendas")
    quando recencia de positivacao global em 90 dias
    frequencia de 20 dias

parametros "Restantes":
    do time("televendas")
    frequencia de 45 dias
```

**Premissas e Pontos Falhos:**
1. **Ordem das Regras:** A regra "Novos" vem antes de "Recorrentes" e "Restantes". Como "Recorrentes" usa `recencia de positivacao global em 90 dias`, ela também capturaria clientes "Novos" se estes tivessem alguma compra (o que contradiz a definição de prospect, mas a ordem garante que o prospect seja identificado primeiro). A regra "Restantes" é a "catch-all" final.
2. **Critério "Restantes":** O pedido não definiu um critério explícito para "Restantes", apenas a frequência. A regra GoBR correspondente é uma cláusula sem `quando` (ou com `quando` vazio/implícito), que captura todos os clientes que não se encaixaram nas regras anteriores.
3. **Segmentos sobrepostos:** Não há sobreposição lógica entre "Prospect" (nunca comprou) e "Compra nos últimos 90 dias" (já comprou), desde que a definição de prospect seja estrita de "sem compras". Se houver clientes prospect com compras recentes (inconsistência de dados), a ordem das regras resolve.
4. **Fidelidade:** Todos os números (5, 90, 20, 45) estão presentes. A ação "agendar" foi convertida para `frequencia de X dias`. O time foi aplicado conforme a premissa.

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12), e o arquivo usa `global`. Confira.

**Verificações:**
- [x] Novos: {"dias": 5}
- [x] Recorrentes: {"dias": 20}
- [x] Restantes: {"dias": 45}

#### Turno 2 (alterar, 30 s, 5663 tokens no maior prompt)

**Usuário:** Pode remover os novos.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Recorrentes":
    do time("televendas")
    quando recencia de positivacao global em 90 dias
    frequencia de 20 dias

parametros "Restantes":
    do time("televendas")
    frequencia de 45 dias
```

Mudança no pedido:
- removido: "Novos: clientes com ciclo de vida prospect, 5 dias"

O que mudou no arquivo:
- "Novos" (parametros): removida

**Verificações:**
- [x] sem regra Novos
- [x] Recorrentes intacta
- [x] Restantes intacta
- [x] sem o 5

#### Turno 3 (desfazer, 2 s, 1028 tokens no maior prompt)

**Usuário:** Pensando bem, desfaz isso.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Novos":
    do time("televendas")
    quando no ciclo de vida prospect com a empresa
    frequencia de 5 dias

parametros "Recorrentes":
    do time("televendas")
    quando recencia de positivacao global em 90 dias
    frequencia de 20 dias

parametros "Restantes":
    do time("televendas")
    frequencia de 45 dias
```

Voltei à versão 1, com o pedido dela:
- Novos: clientes com ciclo de vida prospect, 5 dias
- Recorrentes: compra nos últimos 90 dias, 20 dias
- Restantes: 45 dias

**Verificações:**
- [x] arquivo do turno 1
- [x] arquivo difere do turno 2

### resposta_com_frequencia_do_grupo

#### Turno 1 (inicial, 127 s, 15839 tokens no maior prompt)

**Usuário:** Recorrentes: compra nos últimos 60 dias, 14 dias
Parados: sem compra há mais de 60 dias, 28 dias
Agendar inadimplentes

**Agente:**

```gobr
version 1.0


time "televendas":
    vendedores todostelevendas ativados


parametros "Inadimplentes":
    do time("televendas")
    quando inadimplentes
    frequencia de 21 dias

parametros "Recorrentes":
    do time("televendas")
    quando recencia de positivacao em 60 dias
    frequencia de 14 dias

parametros "Parados":
    do time("televendas")
    quando fora da recencia de positivacao em 60 dias
    frequencia de 28 dias
```

Inadimplentes: o GoBR não tem cláusula para filtrar clientes por situação financeira/inadimplência.

Divergências entre o pedido e as regras (conferente):
- "Inadimplentes": As notas do redator indicam que o GoBR não suporta filtrar por situação financeira/inadimplência, portanto a regra não pode ser implementada conforme o pedido, configurando uma diverência de capacidade técnica vs. requisito. (pedido: "Agendar inadimplentes / Os inadimplentes de 21 em 21 dias.")
- Trecho do pedido sem regra: "Inadimplentes (frequência de 21 dias)"

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

Perguntas feitas:
- Para escrever as regras sem chutar, faltam estes dados no pedido:
- "Inadimplentes": de quantos em quantos dias agendar?
Responda numa mensagem só. -> Os inadimplentes de 21 em 21 dias.

**Verificações:**
- [x] Recorrentes: {"dias": 14}
- [x] Parados: {"dias": 28}
- [x] Inadimplentes: {"dias": 21}

## Conversas de treino da memória

As 10 que guiaram as correções. Total: 85/87 verificações.

| caso | turnos | verificações certas | turnos todos certos | tipos | perguntas | maior prompt por turno (tokens) | s |
|---|---|---|---|---|---|---|---|
| muda_frequencia | 3 | 8/8 | 3/3 | inicial, alterar, duvida | 0 0 0 | 4750 4747 1687 | 59 |
| inclui_segmentos | 3 | 10/10 | 3/3 | inicial, alterar, alterar | 0 0 1 | 4883 4396 4239 | 86 |
| remove_segmento | 2 | 7/7 | 2/2 | inicial, alterar | 0 0 | 5035 5279 | 59 |
| desfaz | 4 | 10/10 | 4/4 | inicial, alterar, desfazer, alterar | 0 0 0 0 | 4750 4718 1056 4785 | 72 |
| lembra_resposta | 2 | 6/6 | 2/2 | inicial, alterar | 1 0 | 5405 4536 | 53 |
| completa_depois | 2 | 5/5 | 2/2 | inicial, alterar | 2 0 | 6120 4997 | 87 |
| referencia | 3 | 7/7 | 3/3 | inicial, duvida, alterar | 0 0 0 | 4764 1779 4690 | 58 |
| pedido_novo | 2 | 9/9 | 2/2 | inicial, novo | 0 0 | 4750 4090 | 53 |
| muda_criterio | 2 | 3/5 | 1/2 | inicial, alterar | 0 0 | 4750 5330 | 49 |
| conversa_longa | 7 | 20/20 | 7/7 | inicial, alterar, alterar, alterar, alterar, alterar, duvida | 0 0 0 1 1 0 0 | 4883 4826 5300 9861 5138 5523 2470 | 261 |

### muda_frequencia

#### Turno 1 (inicial, 25 s, 4750 tokens no maior prompt)

**Usuário:** Ativos: compra nos últimos 30 dias, 14 dias
Inativos: sem compra há mais de 30 dias, 28 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 30 dias
    frequencia de 28 dias
```

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

**Verificações:**
- [x] Ativos: {"dias": 14}
- [x] Inativos: {"dias": 28}

#### Turno 2 (alterar, 25 s, 4747 tokens no maior prompt)

**Usuário:** Troque os ativos para 15 dias.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 15 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 30 dias
    frequencia de 28 dias
```

Mudança no pedido:
- de "Ativos: compra nos últimos 30 dias, 14 dias" para "Ativos: compra nos últimos 30 dias, 15 dias"

O que mudou no arquivo:
- "Ativos" (parametros): saiu `frequencia de 14 dias`, entrou `frequencia de 15 dias`

**Verificações:**
- [x] Ativos: {"dias": 15}
- [x] Inativos: {"dias": 28}
- [x] Inativos intacta
- [x] sem o 14

#### Turno 3 (duvida, 9 s, 1687 tokens no maior prompt)

**Usuário:** E os inativos, ficaram a cada quantos dias?

**Agente:**

Os inativos continuam com frequência de 28 dias.
Isso porque a última alteração (versão 2) modificou apenas os "Ativos" para 15 dias.
A regra dos "Inativos" não foi alterada e permanece em 28 dias.
Portanto, a frequência para inativos não mudou.

**Verificações:**
- [x] arquivo do turno 2
- [x] resposta tem 28

### inclui_segmentos

#### Turno 1 (inicial, 22 s, 4883 tokens no maior prompt)

**Usuário:** Ativos: compra nos últimos 60 dias, 14 dias
Inativos: sem compra há mais de 60 dias, 28 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Inativos":
    do time("televendas")
    quando nao tem venda em 60 dias
    frequencia de 28 dias

parametros "Ativos":
    do time("televendas")
    quando tem venda em 60 dias
    frequencia de 14 dias
```

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

**Verificações:**
- [x] Ativos: {"dias": 14}
- [x] Inativos: {"dias": 28}

#### Turno 2 (alterar, 29 s, 4396 tokens no maior prompt)

**Usuário:** Inclua os prospects, clientes com ciclo de vida prospect, a cada 7 dias.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Prospects":
    do time("televendas")
    quando no ciclo de vida prospect com a empresa
    frequencia de 7 dias

parametros "Inativos":
    do time("televendas")
    quando nao tem venda em 60 dias
    frequencia de 28 dias

parametros "Ativos":
    do time("televendas")
    quando tem venda em 60 dias
    frequencia de 14 dias
```

Mudança no pedido:
- incluído: "Prospects: clientes com ciclo de vida prospect, 7 dias"

O que mudou no arquivo:
- "Prospects" (parametros): incluída

**Verificações:**
- [x] Prospects: {"dias": 7}
- [x] Ativos intacta
- [x] Inativos intacta

#### Turno 3 (alterar, 35 s, 4239 tokens no maior prompt)

**Usuário:** Agora não agende os inadimplentes.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Inadimplentes":
    do time("televendas")
    quando inadimplentes
    nao agendar

parametros "Prospects":
    do time("televendas")
    quando no ciclo de vida prospect com a empresa
    frequencia de 7 dias

parametros "Inativos":
    do time("televendas")
    quando nao tem venda em 60 dias
    frequencia de 28 dias

parametros "Ativos":
    do time("televendas")
    quando tem venda em 60 dias
    frequencia de 14 dias
```

Mudança no pedido:
- incluído: "Inadimplentes: não agendar"

O que mudou no arquivo:
- "Inadimplentes" (parametros): incluída

- "Inadimplentes: não agendar": incluída regra de bloqueio antes das de frequência.
- Ordem mantida: bloqueio primeiro, depois faixas (Prospects, Inativos, Ativos).
- Premissa: "Inadimplentes" aplica-se a todos os clientes inadimplentes, independentemente do status de compra (ativo/inativo/prospect), conforme padrão dos exemplos.

Pontos de atenção na modelagem:
- Lacuna do pedido sem resposta do usuário: "Inadimplentes": quem são esses clientes (o critério)?

Perguntas feitas:
- Para escrever as regras sem chutar, faltam estes dados no pedido:
- "Inadimplentes": quem são esses clientes (o critério)?
Responda numa mensagem só. -> Sem resposta do usuário: siga com a premissa mais provável e diga nas notas qual foi.

**Verificações:**
- [x] Inadimplentes: {"acao": "nao_agendar"}
- [x] Ativos intacta
- [x] Inativos intacta
- [x] Prospects intacta
- [x] Inadimplentes bloqueia antes

### remove_segmento

#### Turno 1 (inicial, 34 s, 5035 tokens no maior prompt)

**Usuário:** Prospects: clientes com ciclo de vida prospect, 7 dias
Ativos: compra nos últimos 90 dias, 14 dias
Demais clientes: 30 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Prospects":
    do time("televendas")
    quando no ciclo de vida prospect com a empresa
    frequencia de 7 dias

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 90 dias
    frequencia de 14 dias

parametros "Demais clientes":
    do time("televendas")
    frequencia de 30 dias
```

**Premissas e Observações:**

1.  **Ordem das Regras:** A regra "Ativos" vem antes de "Demais clientes" para garantir que quem comprou nos últimos 90 dias seja capturado pela faixa de 14 dias, sobrando apenas para a regra final quem está inativo há mais de 90 dias (ou não se enquadra na atividade recente).
2.  **Critério "Demais clientes":** Como o GoBR processa em ordem e a primeira regra que se aplica vence, a última regra sem cláusula `quando` (ou com condição genérica implícita de "quem sobrou") captura os clientes que não foram prospects e não tiveram atividade nos últimos 90 dias.
3.  **Cláusula de Atividade:** Utilizou-se `atividade de 90 dias` baseada nos exemplos de `recencia de positivacao` e na seção 6.1 do manual (`atividade de <<tempo>>`), que verifica se o cliente comprou no período especificado.
4.  **Segmento Prospects:** Utilizou-se `prospects da empresa` conforme o manual (seção 6.1 e 6.7), já que a premissa indica que prospects são sempre da empresa.

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

**Verificações:**
- [x] Prospects: {"dias": 7}
- [x] Ativos: {"dias": 14}
- [x] Demais clientes: {"dias": 30}

#### Turno 2 (alterar, 24 s, 5279 tokens no maior prompt)

**Usuário:** Tire os prospects.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 90 dias
    frequencia de 14 dias

parametros "Demais clientes":
    do time("televendas")
    frequencia de 30 dias
```

Mudança no pedido:
- removido: "Prospects: clientes com ciclo de vida prospect, 7 dias"

O que mudou no arquivo:
- "Prospects" (parametros): removida

**Verificações:**
- [x] sem regra Prospects
- [x] Ativos intacta
- [x] Demais clientes intacta
- [x] sem o 7

### desfaz

#### Turno 1 (inicial, 21 s, 4750 tokens no maior prompt)

**Usuário:** Ativos: compra nos últimos 30 dias, 14 dias
Inativos: sem compra há mais de 30 dias, 28 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 30 dias
    frequencia de 28 dias
```

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

**Verificações:**
- [x] Ativos: {"dias": 14}
- [x] Inativos: {"dias": 28}

#### Turno 2 (alterar, 24 s, 4718 tokens no maior prompt)

**Usuário:** Mude os inativos para 21 dias.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 30 dias
    frequencia de 21 dias
```

Mudança no pedido:
- de "Inativos: sem compra há mais de 30 dias, 28 dias" para "Inativos: sem compra há mais de 30 dias, 21 dias"

O que mudou no arquivo:
- "Inativos" (parametros): saiu `frequencia de 28 dias`, entrou `frequencia de 21 dias`

**Verificações:**
- [x] Inativos: {"dias": 21}
- [x] Ativos intacta

#### Turno 3 (desfazer, 2 s, 1056 tokens no maior prompt)

**Usuário:** Não gostei, volte para a versão anterior.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 30 dias
    frequencia de 28 dias
```

Voltei à versão 1, com o pedido dela:
- Ativos: compra nos últimos 30 dias, 14 dias
- Inativos: sem compra há mais de 30 dias, 28 dias

**Verificações:**
- [x] arquivo do turno 1
- [x] arquivo difere do turno 2

#### Turno 4 (alterar, 24 s, 4785 tokens no maior prompt)

**Usuário:** Agora mude os ativos para 10 dias.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 10 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 30 dias
    frequencia de 28 dias
```

Mudança no pedido:
- de "Ativos: compra nos últimos 30 dias, 14 dias" para "Ativos: compra nos últimos 30 dias, 10 dias"

O que mudou no arquivo:
- "Ativos" (parametros): saiu `frequencia de 14 dias`, entrou `frequencia de 10 dias`

**Verificações:**
- [x] Ativos: {"dias": 10}
- [x] Inativos: {"dias": 28}
- [x] Inativos intacta
- [x] sem o 21

### lembra_resposta

#### Turno 1 (inicial, 28 s, 5405 tokens no maior prompt)

**Usuário:** Ativos: compra nos últimos 30 dias, 14 dias
Inativos: sem compra há mais de 30 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando tem venda do vendedor em 30 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    quando inativos para o vendedor
    frequencia de 28 dias
```

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

Perguntas feitas:
- Para escrever as regras sem chutar, faltam estes dados no pedido:
- "Inativos": agendar ou não agendar?
Responda numa mensagem só. -> Os inativos a cada 28 dias.

**Verificações:**
- [x] Ativos: {"dias": 14}
- [x] Inativos: {"dias": 28}

#### Turno 2 (alterar, 25 s, 4536 tokens no maior prompt)

**Usuário:** Mude os ativos para 7 dias.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando tem venda do vendedor em 30 dias
    frequencia de 7 dias

parametros "Inativos":
    do time("televendas")
    quando inativos para o vendedor
    frequencia de 28 dias
```

Mudança no pedido:
- de "Ativos: compra nos últimos 30 dias, 14 dias" para "Ativos: compra nos últimos 30 dias, 7 dias"

O que mudou no arquivo:
- "Ativos" (parametros): saiu `frequencia de 14 dias`, entrou `frequencia de 7 dias`

**Verificações:**
- [x] Ativos: {"dias": 7}
- [x] Inativos: {"dias": 28}
- [x] Inativos intacta
- [x] até 0 perguntas

### completa_depois

#### Turno 1 (inicial, 55 s, 6120 tokens no maior prompt)

**Usuário:** Ativos: compra nos últimos 30 dias, 14 dias
Inativos: sem compra há mais de 30 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando tem venda do vendedor em 30 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    quando inativos para o vendedor
    nao agendar
```

**Notas:**
1. **Ação "Indefinida" assumida:** Como o usuário não respondeu à pergunta sobre a frequência de "Inativos", assumi a premissa mais conservadora para clientes inativos: `nao agendar` (bloqueio), comum em regras de inatividade para evitar contato desnecessário. Se a intenção for agendar com outra frequência, favor especificar.
2. **Critério "Sem compra há mais de 30 dias":** Utilizei a cláusula `inativos para o vendedor` do manual (6.1) como o filtro padrão de inatividade. Como a regra "Ativos" já captura quem comprou nos últimos 30 dias, a regra "Inativos" capturará efetivamente quem está inativo (sem compra recente).

Pontos de atenção na modelagem:
- Lacuna do pedido sem resposta do usuário: "Inativos": agendar ou não agendar?
- Inativos: Bloqueio depois de regras de frequência: clientes já parametrizados por "Ativos" não serão bloqueados por esta regra.
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

Perguntas feitas:
- Para escrever as regras sem chutar, faltam estes dados no pedido:
- "Inativos": agendar ou não agendar?
Responda numa mensagem só. -> Sem resposta do usuário: siga com a premissa mais provável e diga nas notas qual foi.
- Para o segmento "Inativos" (sem compra há mais de 30 dias), qual deve ser a frequência de agendamento? (Ex: 30 dias, 14 dias, ou não agendar?) -> Sem resposta do usuário: siga com a premissa mais provável e diga nas notas qual foi.

**Verificações:**
- [x] Ativos: {"dias": 14}

#### Turno 2 (alterar, 33 s, 4997 tokens no maior prompt)

**Usuário:** Os inativos são a cada 21 dias.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando tem venda do vendedor em 30 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    quando inativos para o vendedor
    frequencia de 21 dias
```

Mudança no pedido:
- de "Inativos: sem compra há mais de 30 dias" para "Inativos: sem compra há mais de 30 dias, 21 dias"

O que mudou no arquivo:
- "Inativos" (parametros): saiu `nao agendar`, entrou `frequencia de 21 dias`

**Notas:**
1. **Ação "Inativos":** O usuário confirmou que "Inativos" deve ter frequência de 21 dias (agendar), alterando a premissa anterior de "não agendar".
2. **Critério "Inativos":** Mantida a cláusula `inativos para o vendedor` para definir o segmento, conforme o manual e exemplos anteriores.
3. **Ordem das regras:** "Ativos" vem primeiro para garantir que quem comprou nos últimos 30 dias não seja capturado pela regra de inativos (que é mais ampla).

**Verificações:**
- [x] Ativos: {"dias": 14}
- [x] Inativos: {"dias": 21}
- [x] Ativos intacta
- [x] até 0 perguntas

### referencia

#### Turno 1 (inicial, 23 s, 4764 tokens no maior prompt)

**Usuário:** Ativos: compra nos últimos 30 dias, 14 dias
Inativos: sem compra há mais de 90 dias, 28 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 90 dias
    frequencia de 28 dias
```

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

**Verificações:**
- [x] Ativos: {"dias": 14}
- [x] Inativos: {"dias": 28, "numero": 90}

#### Turno 2 (duvida, 8 s, 1779 tokens no maior prompt)

**Usuário:** A partir de quantos dias sem comprar o cliente conta como inativo?

**Agente:**

Na regra atual, um cliente é considerado inativo se não comprar há pelo menos 90 dias. Isso está definido no filtro "inatividade de 90 dias" da regra "Inativos".

**Verificações:**
- [x] arquivo do turno 1
- [x] resposta tem 90

#### Turno 3 (alterar, 28 s, 4690 tokens no maior prompt)

**Usuário:** Aumente esse prazo para 120.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 120 dias
    frequencia de 28 dias
```

Mudança no pedido:
- de "Inativos: sem compra há mais de 90 dias, 28 dias" para "Inativos: sem compra há mais de 120 dias, 28 dias"

O que mudou no arquivo:
- "Inativos" (parametros): saiu `inatividade de 90 dias`, entrou `inatividade de 120 dias`

**Verificações:**
- [x] Inativos: {"dias": 28, "numero": 120}
- [x] Ativos intacta
- [x] sem o 90

### pedido_novo

#### Turno 1 (inicial, 23 s, 4750 tokens no maior prompt)

**Usuário:** Ativos: compra nos últimos 30 dias, 14 dias
Inativos: sem compra há mais de 30 dias, 28 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 30 dias
    frequencia de 28 dias
```

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

**Verificações:**
- [x] Ativos: {"dias": 14}
- [x] Inativos: {"dias": 28}

#### Turno 2 (novo, 30 s, 4090 tokens no maior prompt)

**Usuário:** Esqueça esse pedido, é outro cliente. Novo pedido:
Prospects: clientes com ciclo de vida prospect, 7 dias
Não agendar inadimplentes

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Não agendar Inadimplentes":
    do time("televendas")
    quando inadimplentes
    nao agendar

parametros "Prospects: agendar a cada 7 dias":
    do time("televendas")
    quando no ciclo de vida prospect com a empresa
    frequencia de 7 dias
```

**Observações:**
1. O pedido não especifica o que fazer com os clientes que não são prospects e não são inadimplentes (ex: ativos e inativos adimplentes). A regra de "Prospects" será aplicada apenas a eles; os demais ficarão sem regra explícita neste arquivo (o que pode significar "não agendar" ou depender de regra padrão do sistema, dependendo da configuração do GoBR). Se houver uma regra global de agendamento para o restante, ela deve ser adicionada separadamente.
2. A cláusula `inadimplentes` foi utilizada conforme visto nos exemplos (regra_138, regra_089), assumindo que é uma cláusula válida suportada pelo ambiente, embora não detalhada na seção do manual fornecida (geralmente está em filtros de situação financeira).
3. A cláusula `no ciclo de vida prospect com a empresa` foi extraída do manual (seção 6.7) e dos exemplos.

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

**Verificações:**
- [x] Prospects: {"dias": 7}
- [x] Inadimplentes: {"acao": "nao_agendar"}
- [x] sem regra Ativos
- [x] sem regra Inativos
- [x] sem o 14
- [x] sem o 28
- [x] Inadimplentes bloqueia antes

### muda_criterio

#### Turno 1 (inicial, 21 s, 4750 tokens no maior prompt)

**Usuário:** Ativos: compra nos últimos 30 dias, 14 dias
Inativos: sem compra há mais de 30 dias, 28 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 30 dias
    frequencia de 28 dias
```

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

**Verificações:**
- [x] Ativos: {"dias": 14}
- [x] Inativos: {"dias": 28}

#### Turno 2 (alterar, 28 s, 5330 tokens no maior prompt)

**Usuário:** O corte entre ativo e inativo passa a ser de 45 dias sem compra, as frequências continuam.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 45 dias
    frequencia de 28 dias
```

Mudança no pedido:
- de "Inativos: sem compra há mais de 30 dias, 28 dias" para "Inativos: sem compra há mais de 45 dias, 28 dias"

O que mudou no arquivo:
- "Inativos" (parametros): saiu `inatividade de 30 dias`, entrou `inatividade de 45 dias`

**Verificações:**
- [ ] Ativos: {"dias": 14, "numero": 45}
- [x] Inativos: {"dias": 28}
- [ ] sem o 30

### conversa_longa

#### Turno 1 (inicial, 21 s, 4883 tokens no maior prompt)

**Usuário:** Ativos: compra nos últimos 60 dias, 14 dias
Inativos: sem compra há mais de 60 dias, 28 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Inativos":
    do time("televendas")
    quando nao tem venda em 60 dias
    frequencia de 28 dias

parametros "Ativos":
    do time("televendas")
    quando tem venda em 60 dias
    frequencia de 14 dias
```

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

**Verificações:**
- [x] Ativos: {"dias": 14}
- [x] Inativos: {"dias": 28}

#### Turno 2 (alterar, 24 s, 4826 tokens no maior prompt)

**Usuário:** Troque os ativos para 10 dias.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Inativos":
    do time("televendas")
    quando nao tem venda em 60 dias
    frequencia de 28 dias

parametros "Ativos":
    do time("televendas")
    quando tem venda em 60 dias
    frequencia de 10 dias
```

Mudança no pedido:
- de "Ativos: compra nos últimos 60 dias, 14 dias" para "Ativos: compra nos últimos 60 dias, 10 dias"

O que mudou no arquivo:
- "Ativos" (parametros): saiu `frequencia de 14 dias`, entrou `frequencia de 10 dias`

**Verificações:**
- [x] Ativos: {"dias": 10}
- [x] Inativos intacta

#### Turno 3 (alterar, 25 s, 5300 tokens no maior prompt)

**Usuário:** Os inativos passam para 35 dias.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Inativos":
    do time("televendas")
    quando nao tem venda em 60 dias
    frequencia de 35 dias

parametros "Ativos":
    do time("televendas")
    quando tem venda em 60 dias
    frequencia de 10 dias
```

Mudança no pedido:
- de "Inativos: sem compra há mais de 60 dias, 28 dias" para "Inativos: sem compra há mais de 60 dias, 35 dias"

O que mudou no arquivo:
- "Inativos" (parametros): saiu `frequencia de 28 dias`, entrou `frequencia de 35 dias`

**Verificações:**
- [x] Inativos: {"dias": 35}
- [x] Ativos intacta

#### Turno 4 (alterar, 105 s, 9861 tokens no maior prompt)

**Usuário:** Inclua prospects (ciclo de vida prospect) a cada 7 dias.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Prospects":
    do time("televendas")
    quando no ciclo de vida prospect com a empresa
    frequencia de 7 dias

parametros "Inativos":
    do time("televendas")
    quando nao tem venda em 60 dias
    frequencia de 35 dias

parametros "Ativos":
    do time("televendas")
    quando tem venda em 60 dias
    frequencia de 10 dias
```

Mudança no pedido:
- incluído: "Prospects: ciclo de vida prospect, 7 dias"

O que mudou no arquivo:
- "Prospects" (parametros): incluída

A premissa mais provável é que a ordem lógica de execução (específico para geral) prevalece para evitar conflitos, mas o conferente está sinalizando que a ordem *nominal* ou *estrutural* das regras no arquivo deve respeitar a ordem do pedido sempre que possível, ou que a mudança não justificou uma reordenação das regras existentes.

No entanto, a regra `Inativos` (`nao tem venda em 60 dias`) captura prospects (que não têm venda). Se `Inativos` vem antes de `Prospects`, os prospects são classificados como inativos. Isso é um erro lógico.
Se o conferente insiste na ordem "Inativos, Ativos" (do pedido anterior) e agora adicionamos "Prospects", a única forma de manter a ordem "Ativos, Inativos" para os segmentos originais é colocar Prospects no final? Não, porque Prospects seria inalcançável se Inativos estiver antes.

Vamos reler o erro do conferente: "A ordem das regras que a mudança pedida não cita mudou: antes, Inativos, Ativos."
No arquivo anterior (versão 3), a ordem era:
1. Inativos
2. Ativos

Na minha correção anterior, eu coloquei:
1. Prospects
2. Ativos
3. Inativos

O conferente está dizendo que a ordem de "Inativos" e "Ativos" mudou em relação ao arquivo anterior (que tinha…

Perguntas feitas:
- O pedido original tinha a ordem "Inativos" depois de "Ativos". A mudança solicitada foi apenas incluir "Prospects". Para manter a ordem original dos segmentos já existentes, devo colocar "Prospects" antes de "Ativos" e "Inativos", ou a ordem das regras no arquivo deve seguir estritamente a ordem de aparecimento no pedido (Ativos, Inativos, Prospects)? Note que colocar Prospects primeiro é tecnicamente necessário para evitar que eles sejam capturados pela regra de Inativos (que usa "não tem venda em 60 dias"). -> Sem resposta do usuário: siga com a premissa mais provável e diga nas notas qual foi.

**Verificações:**
- [x] Prospects: {"dias": 7}
- [x] Ativos intacta
- [x] Inativos intacta

#### Turno 5 (alterar, 40 s, 5138 tokens no maior prompt)

**Usuário:** Não agende quem está inadimplente.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Inadimplentes":
    do time("televendas")
    quando inadimplentes
    nao agendar

parametros "Prospects":
    do time("televendas")
    quando no ciclo de vida prospect com a empresa
    frequencia de 7 dias

parametros "Inativos":
    do time("televendas")
    quando nao tem venda em 60 dias
    frequencia de 35 dias

parametros "Ativos":
    do time("televendas")
    quando tem venda em 60 dias
    frequencia de 10 dias
```

Mudança no pedido:
- incluído: "Inadimplentes: não agendar"

O que mudou no arquivo:
- "Inadimplentes" (parametros): incluída

- Ordem das regras: Inadimplentes (bloqueio) -> Prospects (específico) -> Inativos -> Ativos.
- Premissa: "Inadimplentes" foi colocado como primeira regra para bloquear o agendamento, conforme exemplos do manual.
- Premissa: A ordem relativa de Inativos antes de Ativos foi mantida em relação à versão anterior, com Prospects inserido no início para evitar sobreposição lógica.
- O critério "ciclo de vida prospect" foi mapeado para `no ciclo de vida prospect com a empresa` baseado nos exemplos.

Pontos de atenção na modelagem:
- Lacuna do pedido sem resposta do usuário: "Inadimplentes": quem são esses clientes (o critério)?

Perguntas feitas:
- Para escrever as regras sem chutar, faltam estes dados no pedido:
- "Inadimplentes": quem são esses clientes (o critério)?
Responda numa mensagem só. -> Sem resposta do usuário: siga com a premissa mais provável e diga nas notas qual foi.

**Verificações:**
- [x] Inadimplentes: {"acao": "nao_agendar"}
- [x] Ativos intacta
- [x] Inativos intacta
- [x] Prospects intacta
- [x] Inadimplentes bloqueia antes

#### Turno 6 (alterar, 34 s, 5523 tokens no maior prompt)

**Usuário:** Volte os ativos para 12 dias.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Inadimplentes":
    do time("televendas")
    quando inadimplentes
    nao agendar

parametros "Prospects":
    do time("televendas")
    quando no ciclo de vida prospect com a empresa
    frequencia de 7 dias

parametros "Inativos":
    do time("televendas")
    quando nao tem venda em 60 dias
    frequencia de 35 dias

parametros "Ativos":
    do time("televendas")
    quando tem venda em 60 dias
    frequencia de 12 dias
```

Mudança no pedido:
- de "Ativos: compra nos últimos 60 dias, 10 dias" para "Ativos: compra nos últimos 60 dias, 12 dias"

O que mudou no arquivo:
- "Ativos" (parametros): saiu `frequencia de 10 dias`, entrou `frequencia de 12 dias`

Pontos de atenção na modelagem:
- Lacuna do pedido sem resposta do usuário: "Inadimplentes": quem são esses clientes (o critério)?

**Verificações:**
- [x] Ativos: {"dias": 12}
- [x] Inativos intacta
- [x] Prospects intacta

#### Turno 7 (duvida, 10 s, 2470 tokens no maior prompt)

**Usuário:** Qual era a frequência dos ativos no meu primeiro pedido, e qual é a de agora?

**Agente:**

No primeiro pedido (versão 1), a frequência dos ativos era de 14 dias.
Atualmente (versão 6), a frequência dos ativos é de 12 dias.

**Verificações:**
- [x] arquivo do turno 6
- [x] resposta tem 14
- [x] resposta tem 12

## Conversas novas da memória

Escritas com o código congelado. Total: 52/54 verificações.

| caso | turnos | verificações certas | turnos todos certos | tipos | perguntas | maior prompt por turno (tokens) | s |
|---|---|---|---|---|---|---|---|
| duas_mudancas | 2 | 9/9 | 2/2 | inicial, alterar | 0 0 | 8001 5282 | 88 |
| mudanca_global | 2 | 4/6 | 1/2 | inicial, alterar | 0 0 | 14746 7354 | 187 |
| divide_segmento | 2 | 7/7 | 2/2 | inicial, alterar | 0 0 | 4883 22198 | 150 |
| volta_a_versao_1 | 4 | 8/8 | 4/4 | inicial, alterar, alterar, desfazer | 0 0 0 0 | 4750 4762 4966 1115 | 74 |
| duvida_de_cascata | 3 | 7/7 | 3/3 | inicial, duvida, duvida | 2 0 0 | 12682 1832 2492 | 153 |
| muda_a_resposta | 2 | 7/7 | 2/2 | inicial, alterar | 1 0 | 4856 11337 | 82 |
| informal | 3 | 10/10 | 3/3 | inicial, alterar, alterar | 0 0 1 | 4750 4681 9477 | 89 |

### duas_mudancas

#### Turno 1 (inicial, 53 s, 8001 tokens no maior prompt)

**Usuário:** Ativo: Clientes com pedidos nos últimos 60 dias, 14 dias
Risco de inatividade: Clientes com pedidos entre 60 e 90 dias, 7 dias
Inativo: Clientes sem pedidos há mais de 90 dias, 28 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativo":
    do time("televendas")
    quando recencia de positivacao global em 60 dias
    frequencia de 14 dias

parametros "Risco de inatividade":
    do time("televendas")
    quando recencia de positivacao global em 90 dias
    frequencia de 7 dias

parametros "Inativo":
    do time("televendas")
    frequencia de 28 dias
```

O erro "inalcançável" ocorre porque a cláusula `inatividade global de 60 dias` é um superconjunto de `inatividade global de 90 dias`. Ou seja, se o cliente está há mais de 90 dias sem comprar, ele automaticamente está há mais de 60 dias sem comprar. Como a regra "Risco de inatividade" (60-90 dias) foi escrita com `inatividade global de 60 dias`, ela capturaria também os clientes com mais de 90 dias, sobrando nada para a regra "Inativo".

Para corrigir, devemos usar a mesma lógica dos exemplos:
1. **Ativo**: `recencia de positivacao global em 60 dias` (última compra em até 60 dias).
2. **Risco de inatividade**: `recencia de positivacao global em 90 dias` (última compra em até 90 dias). Como as regras rodam em ordem e "Ativo" já pegou os de até 60 dias, esta regra pegará os que compraram entre 60 e 90 dias.
3. **Inativo**: Sem cláusula `quando` (ou regra final), pois pegará todos os clientes que sobraram (ou seja, aqueles que não compraram há mais de 90 dias).

Aqui está o arquivo corrigido:

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12), e o arquivo usa `global`. Confira.

**Verificações:**
- [x] Ativo: {"dias": 14}
- [x] Risco de inatividade: {"dias": 7}
- [x] Inativo: {"dias": 28}

#### Turno 2 (alterar, 36 s, 5282 tokens no maior prompt)

**Usuário:** O risco passa a 5 dias e o ativo a 10.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativo":
    do time("televendas")
    quando recencia de positivacao global em 60 dias
    frequencia de 10 dias

parametros "Risco de inatividade":
    do time("televendas")
    quando recencia de positivacao global em 90 dias
    frequencia de 5 dias

parametros "Inativo":
    do time("televendas")
    frequencia de 28 dias
```

Mudança no pedido:
- de "Ativo: Clientes com pedidos nos últimos 60 dias, 14 dias" para "Ativo: Clientes com pedidos nos últimos 60 dias, 10 dias"
- de "Risco de inatividade: Clientes com pedidos entre 60 e 90 dias, 7 dias" para "Risco de inatividade: Clientes com pedidos entre 60 e 90 dias, 5 dias"

O que mudou no arquivo:
- "Ativo" (parametros): saiu `frequencia de 14 dias`, entrou `frequencia de 10 dias`
- "Risco de inatividade" (parametros): saiu `frequencia de 7 dias`, entrou `frequencia de 5 dias`

**Verificações:**
- [x] Ativo: {"dias": 10}
- [x] Risco de inatividade: {"dias": 5}
- [x] Inativo: {"dias": 28}
- [x] Inativo intacta
- [x] sem o 14
- [x] sem o 7

### mudanca_global

#### Turno 1 (inicial, 129 s, 14746 tokens no maior prompt)

**Usuário:** Ativos: compra nos últimos 45 dias, 14 dias
Inativos: sem compra há mais de 45 dias, 28 dias

**Agente:**

```gobr
parametros "Bloqueio Ativos":
    do time("televendas")
    quando recencia de positivacao global em 45 dias
    nao agendar

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao global em 45 dias
    frequencia de 14 dias
```

O erro "inalcançável" persiste porque, no GoBR, se você define uma regra para "Ativos" (quem comprou nos últimos 45 dias) e depois uma para "Inativos" (quem não comprou há mais de 45 dias), a ordem importa. No entanto, o erro anterior indicava que a regra "Ativos" era inalcançável *por causa de uma regra anterior*. Na minha última entrega, eu tinha removido a regra de bloqueio explícita, mas mantido a lógica.

Vamos analisar a lógica do pedido:
1. **Ativos**: Compra nos últimos 45 dias. Ação: Agendar a cada 14 dias.
2. **Inativos**: Sem compra há mais de 45 dias. Ação: Agendar a cada 28 dias.

Não há um bloqueio de "não agendar" mencionado para nenhum dos dois segmentos. O erro "inalcançável" geralmente ocorre quando uma regra anterior captura todos os clientes que a regra atual tentaria capturar.

Se eu colocar a regra "Ativos" primeiro:
`quando recencia de positivacao global em 45 dias` -> Captura quem comprou em 45 dias.
E a regra "Inativos":
`quando fora da recencia de positivacao global em 45 dias` -> Captura quem não comprou em 45 dias.

Essas duas condições são mutuamente excludentes e cobrem todos os clientes. Nenhuma delas é "inalcançável" pela outra.

Por que o validador…

Erros que ficaram depois de 3 entregas:
- "Bloqueio Ativos": fonte não declarada no arquivo: televendas.
- "Ativos": fonte não declarada no arquivo: televendas.
- "Ativos": inalcançável, todos os clientes dela já foram tratados por regras anteriores.

Pontos de atenção na modelagem:
- Bloqueio Ativos: Fonte não declarada no arquivo: televendas (time/carteira/segmentação inexistente ou declarada com outro nome).
- Ativos: Regra inalcançável: todos os clientes dela já foram tratados antes por "Bloqueio Ativos".
- Ativos: Fonte não declarada no arquivo: televendas (time/carteira/segmentação inexistente ou declarada com outro nome).
- Números do pedido que ficaram de fora do GoBR (ver notas): 28.
- O pedido não diz o time (premissa P11). O arquivo usa .
- O pedido não diz o escopo de compra (premissa P12), e o arquivo usa `global`. Confira.

**Verificações:**
- [ ] Ativos: {"dias": 14}
- [ ] Inativos: {"dias": 28}

#### Turno 2 (alterar, 58 s, 7354 tokens no maior prompt)

**Usuário:** Quero todos os segmentos com a mesma frequência, a cada 10 dias.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando tem venda da empresa em 45 dias
    frequencia de 10 dias

parametros "Inativos":
    do time("televendas")
    quando fora da recencia de positivacao em 45 dias
    frequencia de 10 dias
```

Mudança no pedido:
- de "Ativos: compra nos últimos 45 dias, 14 dias" para "Ativos: compra nos últimos 45 dias, 10 dias"
- de "Inativos: sem compra há mais de 45 dias, 28 dias" para "Inativos: sem compra há mais de 45 dias, 10 dias"

O erro "inalcançável" ocorre porque a regra "Ativos" usa `tem venda da empresa em 45 dias`, que é exatamente a mesma condição da regra de bloqueio anterior. Como o GoBR processa em ordem e a primeira regra que se aplica vence, nenhum cliente chega à regra "Ativos", pois todos que têm venda nos últimos 45 dias já foram "pegos" pelo `nao agendar`.

Para corrigir, a regra "Ativos" deve capturar quem comprou nos últimos 45 dias, mas que **não** está no bloqueio. Como o bloqueio é "compra nos últimos 45 dias", não há como ter uma regra de agendamento para "ativos" (compra recente) se o bloqueio também é "compra recente".

Analisando o pedido:
- Ativos: compra nos últimos 45 dias -> Agendar
- Inativos: sem compra há mais de 45 dias -> Agendar

O erro anterior foi criar um bloqueio para "compra nos últimos 45 dias" e depois tentar agendar "ativos" (que também são compra nos últimos 45 dias). Isso é contraditório. Se o pedido manda agendar os ativos, não deve haver bloqueio para eles. O bloqueio anterior foi uma interpretação equivocada de que "ativos" precisavam ser separados de um bloqueio genérico, mas o pedido não pede bloqueio.

No entanto, olhando os exemplos, muitas vezes há um bloq…

Pontos de atenção na modelagem:
- A cascata mistura escopos de recência de compra (global: Ativos; grupo: Inativos); faixas de escopos diferentes não se excluem automaticamente e podem se sobrepor ou deixar lacunas.
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

**Verificações:**
- [x] Ativos: {"dias": 10, "numero": 45}
- [x] Inativos: {"dias": 10}
- [x] sem o 14
- [x] sem o 28

### divide_segmento

#### Turno 1 (inicial, 24 s, 4883 tokens no maior prompt)

**Usuário:** Ativos: compra nos últimos 60 dias, 14 dias
Inativos: sem compra há mais de 60 dias, 28 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Inativos":
    do time("televendas")
    quando nao tem venda em 60 dias
    frequencia de 28 dias

parametros "Ativos":
    do time("televendas")
    quando tem venda em 60 dias
    frequencia de 14 dias
```

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

**Verificações:**
- [x] Ativos: {"dias": 14}
- [x] Inativos: {"dias": 28}

#### Turno 2 (alterar, 126 s, 22198 tokens no maior prompt)

**Usuário:** Separe os inativos em dois: sem compra entre 60 e 120 dias, a cada 21 dias, e sem compra há mais de 120 dias, a cada 45 dias.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando tem venda em 60 dias
    frequencia de 14 dias

parametros "Inativos 60-120 dias":
    do time("televendas")
    quando recencia de positivacao global entre 61 dias e 120 dias
    frequencia de 21 dias

parametros "Inativos +120 dias":
    do time("televendas")
    quando fora da recencia de positivacao global em 120 dias
    frequencia de 45 dias
```

Mudança no pedido:
- removido: "Inativos: sem compra há mais de 60 dias, 28 dias"
- incluído: "Inativos: sem compra entre 60 e 120 dias, 21 dias"
- incluído: "Inativos: sem compra há mais de 120 dias, 45 dias"

O que mudou no arquivo:
- "Inativos 60-120 dias" (parametros): incluída
- "Inativos +120 dias" (parametros): incluída
- "Inativos" (parametros): removida

O GoBR não tem cláusula para "inatividade entre 60 e 120 dias" exata; usei `recencia de positivacao global entre 61 dias e 120 dias` baseado em exemplos de faixas de recência. A lógica de ordem (Ativos primeiro, depois faixas de inatividade) está preservada.

Pontos de atenção na modelagem:
- A cascata mistura escopos de recência de compra (global: Inativos 60-120 dias, Inativos +120 dias; grupo: Ativos); faixas de escopos diferentes não se excluem automaticamente e podem se sobrepor ou deixar lacunas.

**Verificações:**
- [x] Ativos intacta
- [x] sem o 28
- [x] com o 120
- [x] com o 21
- [x] com o 45

### volta_a_versao_1

#### Turno 1 (inicial, 24 s, 4750 tokens no maior prompt)

**Usuário:** Ativos: compra nos últimos 30 dias, 14 dias
Inativos: sem compra há mais de 30 dias, 28 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 30 dias
    frequencia de 28 dias
```

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

**Verificações:**
- [x] Ativos: {"dias": 14}
- [x] Inativos: {"dias": 28}

#### Turno 2 (alterar, 24 s, 4762 tokens no maior prompt)

**Usuário:** Ativos a cada 9 dias.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 9 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 30 dias
    frequencia de 28 dias
```

Mudança no pedido:
- de "Ativos: compra nos últimos 30 dias, 14 dias" para "Ativos: compra nos últimos 30 dias, 9 dias"

O que mudou no arquivo:
- "Ativos" (parametros): saiu `frequencia de 14 dias`, entrou `frequencia de 9 dias`

**Verificações:**
- [x] Ativos: {"dias": 9}
- [x] Inativos intacta

#### Turno 3 (alterar, 24 s, 4966 tokens no maior prompt)

**Usuário:** E inativos a cada 40.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 9 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 30 dias
    frequencia de 40 dias
```

Mudança no pedido:
- de "Inativos: sem compra há mais de 30 dias, 28 dias" para "Inativos: sem compra há mais de 30 dias, 40 dias"

O que mudou no arquivo:
- "Inativos" (parametros): saiu `frequencia de 28 dias`, entrou `frequencia de 40 dias`

**Verificações:**
- [x] Inativos: {"dias": 40}
- [x] Ativos intacta

#### Turno 4 (desfazer, 2 s, 1115 tokens no maior prompt)

**Usuário:** Volta tudo para a versão 1.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 30 dias
    frequencia de 28 dias
```

Voltei à versão 1, com o pedido dela:
- Ativos: compra nos últimos 30 dias, 14 dias
- Inativos: sem compra há mais de 30 dias, 28 dias

**Verificações:**
- [x] arquivo do turno 1
- [x] arquivo difere do turno 3

### duvida_de_cascata

#### Turno 1 (inicial, 135 s, 12682 tokens no maior prompt)

**Usuário:** Ativos: compra nos últimos 30 dias, 14 dias
Risco: última compra entre 30 e 60 dias, 7 dias
Inativos: sem compra há mais de 60 dias, 28 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 14 dias

parametros "Risco":
    do time("televendas")
    quando recencia de positivacao em 60 dias
    frequencia de 7 dias

parametros "Prospects":
    do time("televendas")
    quando no ciclo de vida prospect com a empresa
    frequencia de 7 dias

parametros "Inativos":
    do time("televendas")
    frequencia de 28 dias
```

Notas:
- Adicionei a regra "Prospects" para excluir clientes que nunca compraram da regra "Inativos", conforme apontado pelo conferente.
- Assumi frequência de 7 dias para Prospects (premissa baseada no exemplo 194).
- A ordem das regras garante a exclusividade: Ativos (<=30d), Risco (30-60d), Prospects (nunca comprou), Inativos (>60d e já comprou).

Wait, if I put Prospects before Inativos, Inativos will catch everyone who is NOT Active, NOT Risk, and NOT Prospect.
Active: <= 30 days.
Risk: <= 60 days (so 30-60 days effectively).
Prospect: Never bought.
Inativos: Everyone else. Who is everyone else? People who haven't bought in > 60 days AND have bought before. This matches the request perfectly.

One detail: The prompt says "Inativos: sem compra há mais de 60 dias".
If I use `recencia de positivacao em 60 dias` for Risco, it catches <= 60 days.
So Inativos catches > 60 days.
This logic holds.

Let's verify the "Risco" definition: "última compra entre 30 e 60 dias".
Rule 1: `recencia de positivacao em 30 dias` -> Catches <= 30.
Rule 2: `recencia de positivacao em 60 dias` -> Catches <= 60. Since <= 30 is already taken, this catches (30, 60].
Rule 3: `no ciclo de vida prospect` ->…

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

Perguntas feitas:
- O segmento "Inativos" deve excluir os clientes que nunca compraram (Prospects)? Ou seja, Inativos refere-se apenas a clientes que já compraram, mas não compram há mais de 60 dias? -> Sem resposta do usuário: siga com a premissa mais provável e diga nas notas qual foi.
- Para corrigir a regra de Inativos (que não deve incluir clientes que nunca compraram), preciso criar uma regra para Prospects. Qual a frequência de agendamento para Prospects? (Ex: 7 dias, 14 dias) -> Sem resposta do usuário: siga com a premissa mais provável e diga nas notas qual foi.

**Verificações:**
- [x] Ativos: {"dias": 14}
- [x] Risco: {"dias": 7}
- [x] Inativos: {"dias": 28}

#### Turno 2 (duvida, 9 s, 1832 tokens no maior prompt)

**Usuário:** Um cliente que comprou há 40 dias cai em qual regra?

**Agente:**

O cliente cai na regra "Risco".

Ele comprou há 40 dias, o que significa que está há menos de 60 dias desde a última compra (saindo de "Inativos") e mais de 30 dias (saindo de "Ativos"). A regra "Risco" captura clientes que compraram nos últimos 60 dias, mas estão há mais de 30 dias sem comprar.

**Verificações:**
- [x] arquivo do turno 1
- [x] resposta tem Risco

#### Turno 3 (duvida, 9 s, 2492 tokens no maior prompt)

**Usuário:** E um que está sem comprar há 100 dias, é agendado de quanto em quanto tempo?

**Agente:**

O cliente cai na regra "Inativos", pois está há mais de 60 dias sem comprar. A frequência de agendamento para essa regra é de 28 dias.

**Verificações:**
- [x] arquivo do turno 1
- [x] resposta tem 28

### muda_a_resposta

#### Turno 1 (inicial, 30 s, 4856 tokens no maior prompt)

**Usuário:** Ativos: compra nos últimos 60 dias, 14 dias
Inativos: sem compra há mais de 60 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 60 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    frequencia de 28 dias
```

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

Perguntas feitas:
- Para escrever as regras sem chutar, faltam estes dados no pedido:
- "Inativos": agendar ou não agendar?
Responda numa mensagem só. -> Agendar os inativos a cada 28 dias.

**Verificações:**
- [x] Ativos: {"dias": 14}
- [x] Inativos: {"dias": 28}

#### Turno 2 (alterar, 52 s, 11337 tokens no maior prompt)

**Usuário:** Na verdade prefiro os inativos a cada 35 dias.

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 60 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    quando fora da recencia de positivacao em 60 dias
    frequencia de 35 dias
```

Mudança no pedido:
- de "Resposta do usuário (Para escrever as regras sem chutar, faltam estes dados no pedido: - "Inativos": agendar ou não agendar? Responda numa mensagem só.): Agendar os inativos a cada 28 dias." para "Pedido do usuário (Para escrever as regras sem chutar, faltam estes dados no pedido: - "Inativos": agendar ou não agendar? Responda numa mensagem só.): Agendar os inativos a cada 35 dias."

O que mudou no arquivo:
- "Inativos" (parametros): saiu `frequencia de 28 dias`, entrou `fora da recencia de positivacao em 60 dias`; `frequencia de 35 dias`

**Verificações:**
- [x] Ativos: {"dias": 14}
- [x] Inativos: {"dias": 35}
- [x] Ativos intacta
- [x] sem o 28
- [x] até 0 perguntas

### informal

#### Turno 1 (inicial, 24 s, 4750 tokens no maior prompt)

**Usuário:** Ativos: compra nos últimos 30 dias, 14 dias
Inativos: sem compra há mais de 30 dias, 28 dias

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 14 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 30 dias
    frequencia de 28 dias
```

Pontos de atenção na modelagem:
- O pedido não diz o time (premissa P11). O arquivo usa "televendas": todos os vendedores de televendas habilitados no Govendas.
- O pedido não diz o escopo de compra (premissa P12): usei o padrão, sem `global` e sem `do vendedor`. Se quer o escopo da empresa ou do vendedor, diga qual.

**Verificações:**
- [x] Ativos: {"dias": 14}
- [x] Inativos: {"dias": 28}

#### Turno 2 (alterar, 24 s, 4681 tokens no maior prompt)

**Usuário:** muda os ativo p 20 dias blz

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 20 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 30 dias
    frequencia de 28 dias
```

Mudança no pedido:
- de "Ativos: compra nos últimos 30 dias, 14 dias" para "Ativos: compra nos últimos 30 dias, 20 dias"

O que mudou no arquivo:
- "Ativos" (parametros): saiu `frequencia de 14 dias`, entrou `frequencia de 20 dias`

**Verificações:**
- [x] Ativos: {"dias": 20}
- [x] Inativos: {"dias": 28}
- [x] Inativos intacta
- [x] sem o 14

#### Turno 3 (alterar, 41 s, 9477 tokens no maior prompt)

**Usuário:** bloqueia quem ta baixado na receita

**Agente:**

```gobr
version 1.0

time "televendas":
    vendedores todostelevendas ativados

parametros "Não agendar Filiais":
    do time("televendas")
    quando e o cliente filial
    nao agendar

parametros "Ativos":
    do time("televendas")
    quando recencia de positivacao em 30 dias
    frequencia de 20 dias

parametros "Inativos":
    do time("televendas")
    quando inatividade de 30 dias
    frequencia de 28 dias
```

Mudança no pedido:
- incluído: "Filiais: não agendar"

O que mudou no arquivo:
- "Não agendar Filiais" (parametros): incluída

Filiais: o GoBR não tem cláusula para "não agendar" baseado apenas no segmento "Filiais" sem um filtro específico como "e o cliente filial". Assumi que "Filiais" se refere a clientes marcados como filiais no sistema, utilizando a cláusula `quando e o cliente filial` vista nos exemplos. Se "Filiais" se referir a outro critério (ex: código de cliente, cidade), por favor, especifique.

Pontos de atenção na modelagem:
- Lacuna do pedido sem resposta do usuário: "Filiais": quem são esses clientes (o critério)?

Perguntas feitas:
- Para escrever as regras sem chutar, faltam estes dados no pedido:
- "Filiais": quem são esses clientes (o critério)?
Responda numa mensagem só. -> Sem resposta do usuário: siga com a premissa mais provável e diga nas notas qual foi.

**Verificações:**
- [x] Ativos: {"dias": 20}
- [x] Inativos: {"dias": 28}
- [x] Ativos intacta
- [x] Inativos intacta

