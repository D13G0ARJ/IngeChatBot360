"""Servicio principal del chatbot: datos locales primero, IA como respaldo."""

from __future__ import annotations

import logging
from dataclasses import replace

from src.config import Settings
from src.core.knowledge_base import Career, Institution, KnowledgeBase
from src.core.local_responder import LocalResponder
from src.core.models import BotReply, ReplySource, Suggestion
from src.core.text import strip_markdown
from src.services.ai_client import AIClient, AIClientError

logger = logging.getLogger(__name__)

_NO_LOCAL_ANSWER = (
    "No tengo esa información en mi base de datos local. Prueba con una de estas opciones "
    "o reformula tu pregunta."
)
_AI_DISABLED_NOTE = "El asistente de IA no está configurado, así que solo puedo usar mis datos locales."
_OVERVIEW_INSTEAD = "Mientras tanto, esto es lo que tengo sobre la carrera."
# Dudas de admisión que se ofrecen como accesos directos si los datos locales las cubren.
_ADMISSION_TOPICS = ("Requisitos de inscripción", "Becas y ayudas", "Cursos de nivelación")


class ChatbotService:
    """Orquesta la conversación y recuerda la carrera de la que se está hablando."""

    def __init__(self, knowledge: KnowledgeBase, ai_client: AIClient | None = None) -> None:
        self._knowledge = knowledge
        self._responder = LocalResponder(knowledge)
        self._ai_client = ai_client
        self._active_career: str | None = None
        # Cambia en cada reinicio: una respuesta que llega tarde no altera la conversación nueva.
        self._conversation = 0

    @classmethod
    def from_settings(cls, settings: Settings) -> ChatbotService:
        """Construye el servicio; si la IA no puede iniciarse, funciona solo con datos locales."""
        knowledge = KnowledgeBase.load(settings.data_dir)
        return cls(knowledge, _build_ai_client(settings, knowledge))

    @property
    def ai_enabled(self) -> bool:
        return self._ai_client is not None

    @property
    def careers(self) -> tuple[Career, ...]:
        """Carreras disponibles, en el orden en que las presenta la institución."""
        return tuple(self._knowledge.careers.values())

    @property
    def institution(self) -> Institution:
        return self._knowledge.institution

    @property
    def admission_shortcuts(self) -> tuple[Suggestion, ...]:
        """Dudas de admisión que los datos locales saben responder."""
        return tuple(Suggestion(topic) for topic in _ADMISSION_TOPICS if self._responder.respond(topic))

    def welcome(self) -> BotReply:
        place = self.institution.place
        careers = _join_names([career.short_name for career in self.careers])
        scope = f" de Ingeniería: {careers}" if careers else " de Ingeniería"
        return BotReply(
            f"Soy IngeChat 360°, tu asistente virtual de la UNEFA{f', {place}' if place else ''}. "
            f"Puedo darte información sobre las carreras{scope}. Pregúntame por el pensum, el perfil "
            "del egresado, las salidas profesionales o los requisitos de inscripción.",
            self.admission_shortcuts,  # Las carreras ya están en la tabla de bienvenida.
            title="¿Qué carrera quieres conocer?",
            sections=self._responder.career_list().sections,
        )

    def reply(self, message: str) -> BotReply:
        """Responde a un mensaje del usuario. Nunca lanza excepciones."""
        conversation = self._conversation
        local = self._responder.respond(message, self._active_career)
        if local is not None:
            logger.info("Respuesta local.")
            self._remember(local.career_key, conversation)
            return local

        mentioned = self._responder.detect_career(message)
        career_key = mentioned.key if mentioned else self._active_career
        self._remember(career_key, conversation)
        career = self._knowledge.careers.get(career_key or "")
        suggestions = self._suggestions_for(career)

        if self._ai_client is None:
            return self._fallback(mentioned, _AI_DISABLED_NOTE, suggestions, career_key)
        try:
            answer = self._ai_client.send(_with_context(message, career if not mentioned else None))
        except AIClientError as exc:
            return self._fallback(mentioned, exc.user_message, suggestions, career_key)
        logger.info("Respuesta generada por la IA.")
        return BotReply(strip_markdown(answer), suggestions, ReplySource.AI, career_key)

    def reset(self) -> None:
        """Comienza una conversación nueva."""
        self._conversation += 1
        self._active_career = None
        if self._ai_client is not None:
            try:
                self._ai_client.reset()
            except Exception:
                logger.exception("No se pudo reiniciar la sesión de IA.")

    # ----------------------------------------------------------- Internos

    def _remember(self, career_key: str | None, conversation: int) -> None:
        if career_key and conversation == self._conversation:
            self._active_career = career_key

    def _suggestions_for(self, career: Career | None) -> tuple[Suggestion, ...]:
        if career is None:
            return self._responder.default_suggestions()
        return self._responder.career_overview(career).suggestions

    def _fallback(
        self,
        mentioned: Career | None,
        reason: str,
        suggestions: tuple[Suggestion, ...],
        career_key: str | None,
    ) -> BotReply:
        """Mejor respuesta posible sin IA: se explica el motivo y se ofrece lo que sí hay."""
        logger.warning("Sin respuesta de la IA: %s", reason)
        if mentioned:
            overview = self._responder.career_overview(mentioned)
            return replace(
                overview,
                text=f"{reason} {_OVERVIEW_INSTEAD}\n\n{overview.text}",
                source=ReplySource.FALLBACK,
            )
        return BotReply(f"{reason}\n\n{_NO_LOCAL_ANSWER}", suggestions, ReplySource.FALLBACK, career_key)


def _with_context(message: str, career: Career | None) -> str:
    """Añade la carrera de la conversación cuando el mensaje no la nombra."""
    if career is None:
        return message
    return f"(Contexto: la conversación trata sobre {career.name}.)\n{message}"


def _build_ai_client(settings: Settings, knowledge: KnowledgeBase) -> AIClient | None:
    if not settings.gemini_api_key:
        logger.warning("GEMINI_API_KEY no está configurada: el chatbot usará solo datos locales.")
        return None
    try:
        from src.services.gemini_client import GeminiClient

        return GeminiClient(
            settings.gemini_api_key,
            settings.gemini_model,
            knowledge_context=knowledge.to_prompt_context(),
            timeout_seconds=settings.request_timeout_seconds,
        )
    except Exception:
        logger.exception("No se pudo iniciar el cliente de Gemini; se usarán solo datos locales.")
        return None


def _join_names(names: list[str]) -> str:
    if len(names) <= 1:
        return "".join(names)
    return f"{', '.join(names[:-1])} y {names[-1]}"
