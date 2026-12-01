# muda_so_o_criterio

## Turno 1 (inicial, 26 s, 4277 tokens no maior prompt)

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

## Turno 2 (alterar, 27 s, 4996 tokens no maior prompt)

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
