from __future__ import annotations

from src.core.chatbot import ChatbotService
from src.core.knowledge_base import KnowledgeBase
from src.core.local_responder import LocalResponder
from src.core.models import ReplySource
from src.services.ai_client import AIClientError
from tests.conftest import FakeAIClient

OPEN_QUESTION = "¿Qué tan difícil es conseguir pasantías en el área?"
CAREER_QUESTION = "¿Por qué sistemas tiene tantas matemáticas al inicio de la carrera?"


def test_welcome_lists_careers_and_admission_shortcuts(knowledge: KnowledgeBase) -> None:
    chatbot = ChatbotService(knowledge)
    welcome = chatbot.welcome()
    assert "Núcleo Miranda, Sede Los Teques" in welcome.text
    assert "Sistemas, Mecánica, Telecomunicaciones y Eléctrica" in welcome.text
    assert welcome.sections[0].rows[0].label == "Ingeniería de Sistemas"
    assert welcome.suggestions == chatbot.admission_shortcuts
    assert welcome.suggestions[0].label == "Requisitos de inscripción"

    responder = LocalResponder(knowledge)
    assert all(responder.respond(shortcut.message) is not None for shortcut in welcome.suggestions)


def test_admission_shortcuts_need_local_data() -> None:
    chatbot = ChatbotService(KnowledgeBase())
    assert chatbot.admission_shortcuts == ()
    assert chatbot.welcome().text  # Sin datos también hay bienvenida.


def test_local_answers_do_not_call_the_ai(knowledge: KnowledgeBase, fake_ai: FakeAIClient) -> None:
    reply = ChatbotService(knowledge, fake_ai).reply("Pensum de Sistemas")
    assert reply.source is ReplySource.LOCAL
    assert fake_ai.messages == []


def test_unknown_questions_go_to_the_ai(knowledge: KnowledgeBase, fake_ai: FakeAIClient) -> None:
    fake_ai.answer = "**Depende** de la empresa."
    reply = ChatbotService(knowledge, fake_ai).reply(OPEN_QUESTION)
    assert reply.source is ReplySource.AI
    assert reply.text == "Depende de la empresa."
    assert fake_ai.messages == [OPEN_QUESTION]


def test_conversation_remembers_the_career(knowledge: KnowledgeBase, fake_ai: FakeAIClient) -> None:
    chatbot = ChatbotService(knowledge, fake_ai)
    chatbot.reply("Ingeniería Mecánica")

    follow_up = chatbot.reply("¿y cuánto dura?")
    assert follow_up.source is ReplySource.LOCAL
    assert "Ingeniería Mecánica" in follow_up.text

    ai_reply = chatbot.reply(OPEN_QUESTION)
    assert ai_reply.career_key == "mecanica"
    assert "Pensum de Mecánica" in [suggestion.message for suggestion in ai_reply.suggestions]


def test_the_ai_is_told_which_career_the_conversation_is_about(
    knowledge: KnowledgeBase, fake_ai: FakeAIClient
) -> None:
    chatbot = ChatbotService(knowledge, fake_ai)
    chatbot.reply("Ingeniería Mecánica")  # Respondido en local: la IA no lo vio.
    chatbot.reply(OPEN_QUESTION)
    chatbot.reply(CAREER_QUESTION)  # Nombra su propia carrera: no hace falta contexto.

    assert fake_ai.messages == [
        f"(Contexto: la conversación trata sobre Ingeniería Mecánica.)\n{OPEN_QUESTION}",
        CAREER_QUESTION,
    ]


def test_reset_forgets_the_career_and_restarts_the_ai(
    knowledge: KnowledgeBase, fake_ai: FakeAIClient
) -> None:
    chatbot = ChatbotService(knowledge, fake_ai)
    chatbot.reply("Ingeniería Mecánica")
    chatbot.reset()

    assert fake_ai.resets == 1
    assert chatbot.reply("¿y cuánto dura?").text.startswith("¿De cuál carrera")


def test_a_reply_that_arrives_after_a_reset_does_not_leak_its_career(knowledge: KnowledgeBase) -> None:
    class ResettingAI(FakeAIClient):
        """Simula que la persona pulsa «Nueva conversación» mientras la IA responde."""

        def send(self, message: str) -> str:
            chatbot.reset()
            return super().send(message)

    chatbot = ChatbotService(knowledge, ResettingAI())
    chatbot.reply("Ingeniería Mecánica")
    chatbot.reply(OPEN_QUESTION)

    assert chatbot.reply("¿y cuánto dura?").text.startswith("¿De cuál carrera")


def test_works_without_ai(knowledge: KnowledgeBase) -> None:
    chatbot = ChatbotService(knowledge)
    assert not chatbot.ai_enabled

    reply = chatbot.reply(OPEN_QUESTION)
    assert reply.source is ReplySource.FALLBACK
    assert "no está configurado" in reply.text
    assert reply.suggestions


def test_ai_failure_is_explained_to_the_user(knowledge: KnowledgeBase) -> None:
    failing = FakeAIClient(error=AIClientError("Se alcanzó el límite de consultas a la IA."))
    reply = ChatbotService(knowledge, failing).reply(OPEN_QUESTION)
    assert reply.source is ReplySource.FALLBACK
    assert reply.text.startswith("Se alcanzó el límite de consultas a la IA.")


def test_ai_failure_falls_back_to_the_career_overview_and_says_why(knowledge: KnowledgeBase) -> None:
    failing = FakeAIClient(error=AIClientError("No pude conectarme con el servicio de IA."))
    reply = ChatbotService(knowledge, failing).reply(CAREER_QUESTION)

    assert reply.source is ReplySource.FALLBACK
    assert reply.title == "Ingeniería de Sistemas"
    assert reply.text.startswith("No pude conectarme con el servicio de IA.")
    assert "La Ingeniería de Sistemas en la UNEFA" in reply.text
    assert reply.sections
    assert reply.career_key == "sistemas"
