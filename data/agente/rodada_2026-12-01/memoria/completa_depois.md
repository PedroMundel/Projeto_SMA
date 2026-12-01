# completa_depois

## Turno 1 (inicial, 55 s, 6120 tokens no maior prompt)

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

## Turno 2 (alterar, 33 s, 4997 tokens no maior prompt)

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
