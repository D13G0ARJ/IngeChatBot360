from __future__ import annotations

import pytest

from src.config import PROJECT_ROOT
from src.core.knowledge_base import KnowledgeBase
from src.services.ai_client import AIClientError


class FakeAIClient:
    """Sustituto de la IA: registra los mensajes y devuelve una respuesta fija o un error."""

    def __init__(self, answer: str = "Respuesta de la IA", error: AIClientError | None = None) -> None:
        self.answer = answer
        self.error = error
        self.messages: list[str] = []
        self.resets = 0

    def send(self, message: str) -> str:
        self.messages.append(message)
        if self.error is not None:
            raise self.error
        return self.answer

    def reset(self) -> None:
        self.resets += 1


@pytest.fixture(scope="session")
def knowledge() -> KnowledgeBase:
    """La base de conocimiento real del proyecto: también valida los archivos de ``data/``."""
    return KnowledgeBase.load(PROJECT_ROOT / "data")


@pytest.fixture
def fake_ai() -> FakeAIClient:
    return FakeAIClient()
