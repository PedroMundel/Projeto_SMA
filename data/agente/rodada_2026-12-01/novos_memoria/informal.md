# informal

## Turno 1 (inicial, 24 s, 4750 tokens no maior prompt)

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

## Turno 2 (alterar, 24 s, 4681 tokens no maior prompt)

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

## Turno 3 (alterar, 41 s, 9477 tokens no maior prompt)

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
