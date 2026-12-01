# resposta_com_frequencia_do_grupo

## Turno 1 (inicial, 127 s, 15839 tokens no maior prompt)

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
