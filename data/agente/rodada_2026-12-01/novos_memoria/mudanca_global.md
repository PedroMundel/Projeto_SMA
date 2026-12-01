# mudanca_global

## Turno 1 (inicial, 129 s, 14746 tokens no maior prompt)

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

## Turno 2 (alterar, 58 s, 7354 tokens no maior prompt)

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
