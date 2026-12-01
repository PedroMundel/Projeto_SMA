# inclui_segmentos

## Turno 1 (inicial, 22 s, 4883 tokens no maior prompt)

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

## Turno 2 (alterar, 29 s, 4396 tokens no maior prompt)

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

## Turno 3 (alterar, 35 s, 4239 tokens no maior prompt)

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
