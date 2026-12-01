# remove_segmento

## Turno 1 (inicial, 34 s, 5035 tokens no maior prompt)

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

## Turno 2 (alterar, 24 s, 5279 tokens no maior prompt)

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
