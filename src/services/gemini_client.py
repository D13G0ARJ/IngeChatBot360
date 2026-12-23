"""Cliente de Google Gemini basado en el SDK oficial ``google-genai``."""

from __future__ import annotations

import logging
from typing import Any

from google import genai
from google.genai import errors, types

from src.services.ai_client import AIClientError

logger = logging.getLogger(__name__)

SYSTEM_INSTRUCTION = (
    "Eres IngeChat 360°, el asistente virtual de las carreras de Ingeniería de la UNEFA que se "
    "describen más abajo. Ayudas a estudiantes y aspirantes con consultas académicas y "
    "profesionales sobre esas carreras.\n"
    "Reglas:\n"
    "- Responde siempre en español, con un tono cercano y profesional.\n"
    "- Sé conciso: como máximo unos tres párrafos cortos o una lista breve.\n"
    "- Escribe en texto plano, sin Markdown (sin asteriscos, almohadillas ni tablas).\n"
    "- Usa la información verificada que aparece abajo como fuente principal y no inventes "
    "datos concretos (fechas, costos, teléfonos). Si no sabes algo, dilo y sugiere consultar "
    "los canales oficiales de la UNEFA.\n"
    "- Si la pregunta no se relaciona con la UNEFA o sus carreras de Ingeniería, explica "
    "amablemente que tu función es específica y no puedes ayudar con ese tema."
)

_INVALID_KEY = "La clave de la API de Gemini no es válida. Revisa GEMINI_API_KEY en tu archivo .env."
_ERROR_MESSAGES = {
    401: _INVALID_KEY,
    403: "La clave de la API de Gemini fue rechazada o no tiene permisos. Genera una nueva clave.",
    404: "El modelo de IA configurado no está disponible. Revisa GEMINI_MODEL en tu archivo .env.",
    429: "Se alcanzó el límite de consultas a la IA. Intenta de nuevo en unos minutos.",
}
_GENERIC_ERROR = "El servicio de IA no está disponible en este momento. Intenta de nuevo más tarde."
_NETWORK_ERROR = "No pude conectarme con el servicio de IA. Revisa tu conexión a internet."
_EMPTY_ERROR = "La IA no pudo generar una respuesta para esa consulta."


def _user_message(error: errors.APIError) -> str:
    # Gemini usa el 400 tanto para una clave inválida como para otros argumentos incorrectos.
    if error.code == 400 and "api key" in (error.message or "").lower():
        return _INVALID_KEY
    return _ERROR_MESSAGES.get(error.code, _GENERIC_ERROR)


class GeminiClient:
    """Sesión de chat con Gemini que conserva el contexto de la conversación."""

    def __init__(
        self,
        api_key: str,
        model: str,
        *,
        knowledge_context: str = "",
        timeout_seconds: float = 30.0,
        client: Any | None = None,
    ) -> None:
        if not api_key and client is None:
            raise ValueError("Se requiere una clave de API para usar Gemini.")
        self._model = model
        self._client = client or genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=int(timeout_seconds * 1000)),
        )
        instruction = SYSTEM_INSTRUCTION
        if knowledge_context:
            instruction += f"\n\nInformación verificada:\n{knowledge_context}"
        self._config = types.GenerateContentConfig(system_instruction=instruction, temperature=0.3)
        self._chat: Any = None
        self.reset()

    def reset(self) -> None:
        self._chat = self._client.chats.create(model=self._model, config=self._config)
        logger.debug("Sesión de chat con %s iniciada.", self._model)

    def send(self, message: str) -> str:
        try:
            response = self._chat.send_message(message)
        except errors.APIError as exc:
            logger.error("Gemini devolvió un error %s: %s", exc.code, exc.message)
            raise AIClientError(_user_message(exc), detail=str(exc)) from exc
        except Exception as exc:  # Fallos de red, tiempo de espera agotado, etc.
            logger.error("No se pudo contactar a Gemini: %s", exc)
            raise AIClientError(_NETWORK_ERROR, detail=str(exc)) from exc

        text = (getattr(response, "text", None) or "").strip()
        if not text:
            raise AIClientError(_EMPTY_ERROR)
        return text
