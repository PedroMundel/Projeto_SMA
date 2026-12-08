# Demo pela interface web (PC com o modelo, notebook na apresentação)

O PC roda o modelo e a interface; o notebook só abre a página, por um túnel SSH dentro da rede do Hamachi. A
interface escuta só em `127.0.0.1` do PC, então ninguém na rede do Hamachi a vê sem o túnel.

## No PC, antes de sair de casa

1. Hamachi ligado e na mesma rede do notebook. Anote o IP do Hamachi do PC (começa com `25.`).
2. Servidor SSH do Windows ligado (Configurações › Sistema › Recursos opcionais › Servidor OpenSSH; serviço
   `sshd` em execução e com início automático).
3. Energia: o PC não pode suspender nem hibernar.
4. Num terminal, o modelo (leva uns 20 s para ficar pronto):

```powershell
& E:\tools\llama.cpp-b11770\llama-server.exe -m E:\tools\models\Qwen3.6-35B-A3B-UD-IQ4_XS.gguf -ngl 999 --n-cpu-moe 30 -c 32768 -np 1 --jinja --host 127.0.0.1 --port 8080
```

5. Em outro terminal, na pasta do projeto, a interface:

```powershell
$env:CUDA_VISIBLE_DEVICES='-1'; $env:HF_HUB_OFFLINE='1'; $env:PYTHONIOENCODING='utf-8'; python -m gobr web --conversa demo
```

## No notebook, na hora

1. Hamachi ligado.
2. O túnel (deixe esse terminal aberto durante a demo):

```powershell
ssh -N -L 7860:127.0.0.1:7860 <usuário do Windows>@<IP do Hamachi do PC>
```

3. No navegador: `http://localhost:7860`.

## O que mostrar (mensagens que já funcionaram nas rodadas de teste)

1. Pedido: `Ativos: compra nos últimos 30 dias, 14 dias. Inativos: sem compra há mais de 30 dias, 28 dias`
   (enquanto roda, abra "Passos do grafo" e mostre os nós passando).
2. Mudança: `inativos a cada 21 dias` (a resposta mostra só a regra que mudou).
3. Dúvida: `Um cliente que comprou há 40 dias cai em qual regra?` (uns 10 s).
4. Desfazer: `Volta para a versão 1` (2 s).
5. Pergunta do agente: um pedido sem frequência, como `Ativos: compra nos últimos 30 dias, 14 dias. Inativos: sem
   compra há mais de 30 dias`. Responda na caixa, ou clique em "Seguir sem responder" para mostrar a premissa.

O painel da direita mostra o pedido vigente, as versões e os turnos. "Nova conversa" começa outra; "Retomar" volta a
uma conversa pelo nome.

## Se algo der errado

- **A página recarregou ou o túnel caiu no meio de um turno:** o estado de cada passo fica no banco. Reabra a
  página (ou clique em "Retomar"): o turno continua de onde parou.
- **"Erro: APIConnectionError":** o llama-server não está no ar. Suba-o e clique em "Retomar".
- **O túnel não conecta:** confira o Hamachi nas duas pontas e o `sshd` no PC. Sem rede, use as conversas gravadas em
  `data/agente/rodada_2026-12-01/` e os exemplos dos slides.
- **O agente faz uma pergunta estranha** (já aconteceu: perguntou ao usuário sobre um erro do validador): clique em
  "Seguir sem responder"; o turno termina e mostra o arquivo.

## Ensaio antes de terça

Faça a demo inteira uma vez com o notebook fora da rede de casa (o 4G do celular serve), para testar o Hamachi e o
túnel como serão na universidade.
