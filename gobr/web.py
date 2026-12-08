"""Interface web (Gradio) do agente: a mesma conversa da linha de comando, com o progresso do grafo nó a nó.

Usa o mesmo grafo e o mesmo banco de `python -m gobr agente`, então uma conversa começada num retoma no outro.
Escuta só em 127.0.0.1; de outra máquina, abra por um túnel SSH (`ssh -L 7860:127.0.0.1:7860 <usuário>@<pc>`).
"""
import time
import traceback
from collections.abc import Iterator

from langgraph.types import Command

from gobr import agent, memory

STEPS = {
    "receber": "Recebendo a mensagem",
    "interpretar": "Interpretando a mensagem (LLM)",
    "explicar": "Explicando pela tabela da cascata (LLM)",
    "desfazer": "Voltando à versão pedida",
    "lembrar": "Guardando o turno na memória",
    "triagem": "Triagem: separando os segmentos (LLM)",
    "perguntar_lacunas": "Perguntando o que falta",
    "preparar": "Buscando exemplos e seções do manual",
    "agente": "Agente escrevendo o arquivo (LLM)",
    "ferramentas": "Rodando as buscas pedidas pelo agente",
    "perguntar": "Agente perguntando ao usuário",
    "validar": "Validando com o parser e a cascata",
    "conferir": "Conferindo cada regra com o pedido",
    "responder": "Montando a resposta",
}
NO_ANSWER_LABEL = "(seguir sem responder)"


def step_text(node: str, change: dict) -> str:
    """Uma linha sobre o que o nó acabou de fazer, com o detalhe que o estado devolvido mostra."""
    text = STEPS.get(node, node)
    if node == "triagem":
        segments, gaps = change.get("segmentos") or [], change.get("lacunas") or []
        text += f": {len(segments)} segmento(s), {len(gaps)} lacuna(s)"
    elif node == "interpretar" and change.get("tipo"):
        text += f": {change['tipo']}"
    elif node == "preparar":
        text += f": {len(change.get('exemplos') or [])} exemplo(s)"
    elif node == "agente":
        calls = (change.get("mensagens") or [{}])[-1].get("tool_calls") or []
        if calls:
            text = "Agente pediu: " + "; ".join(_call_text(c) for c in calls)
        else:
            text += ": entregou"
    elif node == "validar":
        errors = change.get("erros") or []
        text += f": {len(errors)} erro(s), volta ao agente" if errors else ": passou"
    elif node == "conferir":
        divergences = change.get("divergencias") or []
        text += f": {len(divergences)} divergência(s)" if divergences else ": confere"
    return text


def _call_text(call: dict) -> str:
    args = agent._arguments(call)  # JSON quebrado ou que não é um objeto vira {}
    detail = args.get("consulta") or args.get("pergunta") or ""
    return f'{call["function"]["name"]}("{memory.short(str(detail), 60)}")' if detail else call["function"]["name"]


def turn_events(graph, thread: str, message: str | None) -> Iterator[tuple[str, str]]:
    """Um turno: ('passo', texto) a cada nó e, no fim, ('pergunta', texto) ou ('resposta', texto).

    Se o grafo está parado numa pergunta, a mensagem é a resposta a ela (vazia = seguir sem responder);
    senão, é um turno novo, como na linha de comando. `message=None` continua um turno que parou no meio
    (a página fechou ou o servidor do LLM caiu): o estado de cada nó já está no banco.
    """
    config = agent.thread_config(thread)
    pending = graph.get_state(config).interrupts
    payload = None if message is None else Command(resume=message) if pending else {"mensagem": message}
    for update in graph.stream(payload, config, stream_mode="updates"):
        for node, change in update.items():
            if node != "__interrupt__":
                yield "passo", step_text(node, change or {})
    snapshot = graph.get_state(config)
    if snapshot.interrupts:
        yield "pergunta", snapshot.interrupts[0].value["pergunta"]
    else:
        yield "resposta", snapshot.values.get("resposta", "")


def unfinished(graph, thread: str) -> bool:
    """O turno parou no meio sem uma pergunta pendente: dá para continuá-lo de onde parou."""
    snapshot = graph.get_state(agent.thread_config(thread))
    return bool(snapshot.next) and not snapshot.interrupts


def memory_text(graph, thread: str) -> str:
    """O painel ao lado do chat: o mesmo que `/memoria` mostra no terminal, e o estado do turno."""
    snapshot = graph.get_state(agent.thread_config(thread))
    status = ("\n\nAguardando a resposta à pergunta." if snapshot.interrupts else
              "\n\nUm turno parou no meio: clique em Retomar para continuá-lo." if snapshot.next else "")
    values = snapshot.values
    if not values.get("turnos"):
        return f"**{thread}**\n\nAinda não há versão guardada.{status}"
    current = values.get("versao_atual")
    lines = [f"**{thread}**{status}", "", "**Pedido vigente**", ""]
    lines += [f"- {memory.short(line, 200)}" for line in values.get("pedido") or []]
    lines += ["", "**Versões**", ""]
    lines += [f'- {v["n"]}{" (atual)" if v["n"] == current else ""}, a partir da {v["pai"] or "estaca zero"}'
              for v in values.get("versoes") or []]
    lines += ["", "**Turnos**", ""]
    lines += [f'- {t["n"]} ({t["tipo"]}): {memory.short(t["mensagem"], 120)}' for t in values["turnos"]]
    return "\n".join(lines)


def new_name() -> str:
    return time.strftime("conversa-%Y%m%d-%H%M%S")


def build_app(graph, default_thread: str = ""):
    import gradio as gr  # import tardio: o resto do pacote e os testes do turno não precisam do Gradio

    def respond(message: str, history: list, thread: str):
        thread = thread.strip() or new_name()
        if not message.strip() and not graph.get_state(agent.thread_config(thread)).interrupts:
            yield history, "", memory_text(graph, thread), thread  # nada a responder e nenhum pedido escrito
            return
        history = list(history or []) + [{"role": "user", "content": message.strip() or NO_ANSWER_LABEL}]
        yield from run_turn(history, thread, message.strip())

    def run_turn(history: list, thread: str, message: str | None):
        steps: list[str] = []
        progress = {"role": "assistant", "content": "…", "metadata": {"title": "Passos do grafo", "status": "pending"}}
        history.append(progress)
        yield history, "", memory_text(graph, thread), thread
        started = time.monotonic()
        try:
            for kind, text in turn_events(graph, thread, message):
                if kind == "passo":
                    steps.append(text)
                    progress["content"] = "\n".join(f"- {s}" for s in steps)
                else:
                    progress["metadata"] = {"title": f"Passos do grafo ({len(steps)}, {time.monotonic() - started:.0f} s)",
                                            "status": "done"}
                    history.append({"role": "assistant", "content": text if kind == "resposta" else f"**Pergunta:** {text}"})
                yield history, "", memory_text(graph, thread), thread
        except Exception as exc:  # servidor do LLM fora do ar, por exemplo: a conversa fica guardada
            traceback.print_exc()  # no terminal do PC, para separar um defeito do pacote de um servidor fora do ar
            progress["metadata"] = {"title": "Passos do grafo (interrompido)", "status": "done"}
            history.append({"role": "assistant", "content": f"**Erro:** {type(exc).__name__}: {exc}\n\n"
                            "A conversa está guardada. Confira o servidor do modelo e clique em Retomar."})
            yield history, "", memory_text(graph, thread), thread

    def resume(thread: str):
        """Mostra onde a conversa está; se um turno parou no meio, continua de onde parou."""
        thread = thread.strip() or new_name()
        snapshot = graph.get_state(agent.thread_config(thread))
        turns = len(snapshot.values.get("turnos") or [])
        text = f"Conversa **{thread}** retomada: {turns} turno(s)." if turns else f"Conversa **{thread}** começada."
        if snapshot.interrupts:
            text += f"\n\n**Pergunta pendente:** {snapshot.interrupts[0].value['pergunta']}"
        history = [{"role": "assistant", "content": text}]
        if unfinished(graph, thread):
            history[0]["content"] += "\n\nO último turno parou no meio; continuando de onde parou."
            yield from run_turn(history, thread, None)
            return
        yield history, "", memory_text(graph, thread), thread

    def fresh():
        yield from resume(new_name())

    def on_load(saved: str):
        """Ao abrir ou recarregar a página, volta à conversa em que o navegador estava, não à do início do servidor."""
        yield from resume(saved or start_name)

    def skip_question(history: list, thread: str):
        yield from respond("", history, thread)

    start_name = default_thread or new_name()
    with gr.Blocks(title="Assistente GoBR") as app:
        saved = gr.BrowserState("")  # o nome da conversa aberta neste navegador, para sobreviver a um F5
        gr.Markdown("## Assistente GoBR\nDescreva as regras de agendamento em português. Depois da resposta, "
                    "dá para mudar uma regra, tirar uma dúvida ou pedir para voltar a uma versão.")
        with gr.Row():
            with gr.Column(scale=3):
                chat = gr.Chatbot(label="Conversa", height=640)
                box = gr.Textbox(show_label=False, lines=3,
                                 placeholder="Ex.: Ativos: compra nos últimos 30 dias, 14 dias. "
                                             "Inativos: sem compra há mais de 30 dias, 28 dias")
                with gr.Row():
                    send = gr.Button("Enviar", variant="primary")
                    skip = gr.Button("Seguir sem responder")
            with gr.Column(scale=2):
                name = gr.Textbox(label="Nome da conversa", value=start_name)
                with gr.Row():
                    load = gr.Button("Retomar")
                    new = gr.Button("Nova conversa")
                panel = gr.Markdown()
        outputs = [chat, box, panel, name]
        # um só limite para todos os botões: dois turnos ao mesmo tempo dobrariam as chamadas ao LLM (um slot só)
        # e gravariam estados conflitantes da mesma conversa
        one_at_a_time = {"concurrency_id": "agente", "concurrency_limit": 1}
        send.click(respond, [box, chat, name], outputs, **one_at_a_time)
        box.submit(respond, [box, chat, name], outputs, **one_at_a_time)
        skip.click(skip_question, [chat, name], outputs, **one_at_a_time)
        load.click(resume, [name], outputs, **one_at_a_time)
        new.click(fresh, [], outputs, **one_at_a_time)
        app.load(on_load, [saved], outputs, **one_at_a_time)
        name.change(lambda current: current, [name], [saved])
    return app.queue()
