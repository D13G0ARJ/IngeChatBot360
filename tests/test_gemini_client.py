from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest

pytest.importorskip("google.genai")

from google.genai import errors

from src.services.ai_client import AIClientError
from src.services.gemini_client import GeminiClient


class FakeChat:
    def __init__(self, outcome: Any) -> None:
        self.outcome = outcome
        self.sent: list[str] = []

    def send_message(self, message: str) -> Any:
        self.sent.append(message)
        if isinstance(self.outcome, Exception):
            raise self.outcome
        return SimpleNamespace(text=self.outcome)


class FakeSdkClient:
    """Imita la parte de ``genai.Client`` que usa la aplicación."""

    def __init__(self, outcome: Any = "Hola") -> None:
        self.outcome = outcome
        self.created: list[dict[str, Any]] = []
        self.chats = SimpleNamespace(create=self._create)

    def _create(self, **kwargs: Any) -> FakeChat:
        self.created.append(kwargs)
        return FakeChat(self.outcome)


def make_client(sdk: FakeSdkClient, **kwargs: Any) -> GeminiClient:
    return GeminiClient("", "modelo-de-prueba", client=sdk, **kwargs)


def test_requires_api_key() -> None:
    with pytest.raises(ValueError, match="clave"):
        GeminiClient("", "modelo")


def test_session_uses_model_and_grounded_system_instruction() -> None:
    sdk = FakeSdkClient()
    make_client(sdk, knowledge_context="Duración: 10 semestres")

    created = sdk.created[0]
    assert created["model"] == "modelo-de-prueba"
    instruction = created["config"].system_instruction
    assert "IngeChat 360°" in instruction
    assert "Duración: 10 semestres" in instruction


def test_send_returns_clean_text() -> None:
    client = make_client(FakeSdkClient("  Respuesta  \n"))
    assert client.send("hola") == "Respuesta"


def test_reset_starts_a_new_session() -> None:
    sdk = FakeSdkClient()
    client = make_client(sdk)
    client.reset()
    assert len(sdk.created) == 2


@pytest.mark.parametrize("empty", ["", "   ", None])
def test_empty_response_is_an_error(empty: str | None) -> None:
    with pytest.raises(AIClientError):
        make_client(FakeSdkClient(empty)).send("hola")


@pytest.mark.parametrize(
    ("status", "expected_fragment"),
    [(403, "rechazada"), (404, "GEMINI_MODEL"), (429, "límite"), (500, "no está disponible")],
)
def test_api_errors_become_friendly_messages(status: int, expected_fragment: str) -> None:
    api_error = errors.APIError(status, {"error": {"message": "detalle técnico", "status": "X"}})
    client = make_client(FakeSdkClient(api_error))

    with pytest.raises(AIClientError) as caught:
        client.send("hola")

    assert expected_fragment in caught.value.user_message
    assert "detalle técnico" not in caught.value.user_message


@pytest.mark.parametrize(
    ("detail", "expected_fragment"),
    [
        ("API key not valid. Please pass a valid API key.", "no es válida"),
        ("Request too large", "no está disponible"),
    ],
)
def test_bad_request_only_blames_the_key_when_the_api_says_so(detail: str, expected_fragment: str) -> None:
    api_error = errors.APIError(400, {"error": {"message": detail, "status": "INVALID_ARGUMENT"}})
    with pytest.raises(AIClientError) as caught:
        make_client(FakeSdkClient(api_error)).send("hola")
    assert expected_fragment in caught.value.user_message


def test_network_errors_become_friendly_messages() -> None:
    client = make_client(FakeSdkClient(TimeoutError("timed out")))
    with pytest.raises(AIClientError) as caught:
        client.send("hola")
    assert "conexión" in caught.value.user_message
