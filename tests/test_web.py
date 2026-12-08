import importlib.util
import unittest

from gobr import agent, web
from tests.test_agent import REQUEST, TRIAGED, VALID, AgentFixture, ScriptedChat, call, fenced

GAP = {"segmentos": [TRIAGED["segmentos"][0], {**TRIAGED["segmentos"][1], "frequencia_dias": 0}]}


class TurnEventsTest(AgentFixture):
    """O turno da interface web: os passos do grafo, a pergunta e a resposta, com o LLM falso."""

    def graph(self, chat):
        return agent.build_graph(agent.Resources(self.examples, self.manual, self.embedder, chat))

    def test_first_turn_shows_the_steps_and_ends_with_the_file(self):
        events = list(web.turn_events(self.graph(ScriptedChat(fenced(VALID))), "t", REQUEST))
        kinds = [kind for kind, _ in events]
        self.assertEqual(kinds[-1], "resposta")
        self.assertTrue(all(kind == "passo" for kind in kinds[:-1]))
        steps = [text for kind, text in events if kind == "passo"]
        self.assertTrue(any(s.startswith("Triagem") and "0 lacuna" in s for s in steps), steps)
        self.assertIn("Validando com o parser e a cascata: passou", steps)
        self.assertIn("frequencia de 14 dias", events[-1][1])

    def test_question_then_the_answer_resumes_the_same_turn(self):
        graph = self.graph(ScriptedChat(fenced(VALID), triage=[GAP, TRIAGED]))
        first = list(web.turn_events(graph, "t", REQUEST))
        self.assertEqual(first[-1][0], "pergunta")
        self.assertIn("de quantos em quantos dias", first[-1][1])
        second = list(web.turn_events(graph, "t", "28 dias"))
        self.assertEqual(second[-1][0], "resposta")
        self.assertFalse(any(s.startswith("Interpretando") for _, s in second))  # é a resposta, não um turno novo

    def test_empty_answer_goes_on_without_answering(self):
        graph = self.graph(ScriptedChat(fenced(VALID), triage=[GAP]))
        self.assertEqual(list(web.turn_events(graph, "t", REQUEST))[-1][0], "pergunta")
        events = list(web.turn_events(graph, "t", ""))
        self.assertEqual(events[-1][0], "resposta")
        self.assertIn("sem resposta", events[-1][1].lower())

    def test_second_message_is_interpreted(self):
        doubt = {"tipo": "duvida", "versao": 0, "operacoes": []}
        graph = self.graph(ScriptedChat(fenced(VALID), "Cai na regra Ativo.", interpret=[doubt]))
        list(web.turn_events(graph, "t", REQUEST))
        events = list(web.turn_events(graph, "t", "Quem comprou há 10 dias cai em qual regra?"))
        steps = [text for kind, text in events if kind == "passo"]
        self.assertTrue(any(s.startswith("Interpretando") and "duvida" in s for s in steps), steps)
        self.assertEqual(events[-1][0], "resposta")

    def test_memory_panel(self):
        graph = self.graph(ScriptedChat(fenced(VALID), triage=[GAP, TRIAGED]))
        self.assertIn("Ainda não há versão", web.memory_text(graph, "t"))
        list(web.turn_events(graph, "t", REQUEST))
        self.assertIn("Aguardando a resposta", web.memory_text(graph, "t"))
        list(web.turn_events(graph, "t", "28 dias"))
        panel = web.memory_text(graph, "t")
        for piece in ("**Pedido vigente**", "- 1 (atual), a partir da estaca zero", "- 1 (inicial): Ativo"):
            self.assertIn(piece, panel)
        self.assertNotIn("Aguardando", panel)

    def test_turn_cut_in_the_middle_is_continued(self):
        """A página fechou no meio (o Gradio fecha o gerador): o turno continua de onde parou."""
        chat = ScriptedChat(fenced(VALID))
        graph = self.graph(chat)
        events = web.turn_events(graph, "t", REQUEST)
        for kind, text in events:
            if text.startswith("Buscando exemplos"):
                break
        events.close()
        self.assertTrue(web.unfinished(graph, "t"))
        self.assertIn("parou no meio", web.memory_text(graph, "t"))
        rest = list(web.turn_events(graph, "t", None))
        self.assertEqual(rest[-1][0], "resposta")
        self.assertFalse(any(text.startswith("Triagem") for _, text in rest))  # não refaz o que já estava feito
        self.assertFalse(web.unfinished(graph, "t"))


class StepTextTest(unittest.TestCase):
    def test_tool_calls_are_named_with_the_query(self):
        change = {"mensagens": [call("buscar_manual", {"consulta": "inadimplentes"})]}
        self.assertEqual(web.step_text("agente", change), 'Agente pediu: buscar_manual("inadimplentes")')

    def test_arguments_that_are_not_an_object_do_not_break_the_turn(self):
        for arguments in ("null", "[1]", '"x"', "{quebrado"):
            change = {"mensagens": [call("buscar_manual", arguments)]}
            self.assertEqual(web.step_text("agente", change), "Agente pediu: buscar_manual", arguments)

    def test_errors_and_divergences_are_counted(self):
        self.assertIn("2 erro(s), volta ao agente", web.step_text("validar", {"erros": ["a", "b"]}))
        self.assertIn("1 divergência(s)", web.step_text("conferir", {"divergencias": ["x"]}))
        self.assertTrue(web.step_text("conferir", {}).endswith(": confere"))


@unittest.skipUnless(importlib.util.find_spec("gradio"), "Gradio não instalado")
class BuildAppTest(AgentFixture):
    def test_the_page_is_built(self):
        graph = agent.build_graph(agent.Resources(self.examples, self.manual, self.embedder, ScriptedChat("x")))
        app = web.build_app(graph, "demo")
        self.assertEqual(app.title, "Assistente GoBR")

    def test_every_turn_shares_one_queue(self):
        """Retomar durante um turno não pode rodar outro turno em paralelo na mesma conversa."""
        graph = agent.build_graph(agent.Resources(self.examples, self.manual, self.embedder, ScriptedChat("x")))
        app = web.build_app(graph, "demo")
        turns = [f for f in app.fns.values() if getattr(f.fn, "__name__", "") in
                 ("respond", "skip_question", "resume", "fresh", "on_load")]
        self.assertEqual(len(turns), 6)  # enviar, Enter, pular, retomar, nova e abrir a página
        self.assertEqual({(f.concurrency_id, f.concurrency_limit) for f in turns}, {("agente", 1)})
