"""Punto de entrada: compone las dependencias y lanza la interfaz gráfica."""

from __future__ import annotations

import logging

from src.config import load_settings
from src.core.chatbot import ChatbotService
from src.logging_config import configure_logging

logger = logging.getLogger(__name__)


def main() -> None:
    settings = load_settings()
    configure_logging(settings.log_level)

    # La interfaz se importa aquí para que el núcleo pueda usarse (y probarse)
    # en entornos sin entorno gráfico.
    from src.gui.app import ChatWindow

    chatbot = ChatbotService.from_settings(settings)
    logger.info("Iniciando IngeChat 360° (IA %s).", "activa" if chatbot.ai_enabled else "desactivada")
    ChatWindow(chatbot, settings).mainloop()


if __name__ == "__main__":
    main()
