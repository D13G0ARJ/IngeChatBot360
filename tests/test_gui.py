"""Prueba de humo de la interfaz: construye la ventana real y recorre una conversación."""

from __future__ import annotations

import time
import tkinter as tk
from collections.abc import Iterator

import pytest

from src.config import load_settings
from src.core.chatbot import ChatbotService
from src.core.knowledge_base import KnowledgeBase
from tests.conftest import FakeAIClient

ctk = pytest.importorskip("customtkinter")

from src.gui.app import ChatWindow  # noqa: E402
from src.gui.widgets.entries import BotEntry, UserEntry  # noqa: E402


@pytest.fixture(scope="module")
def shared_window(knowledge: KnowledgeBase) -> Iterator[tuple[ChatWindow, FakeAIClient]]:
    """Una sola ventana para todo el módulo: Tk no tolera bien crear y destruir varias raíces."""
    ai = FakeAIClient()
    try:
        app = ChatWindow(ChatbotService(knowledge, ai), load_settings())
    except tk.TclError as exc:  # Sin pantalla disponible (p. ej. CI sin entorno gráfico).
        pytest.skip(f"No hay entorno gráfico: {exc}")
    app.callback_errors = []
    app.report_callback_exception = lambda *error: app.callback_errors.append(error)
    yield app, ai
    app.destroy()


@pytest.fixture
def fake_ai(shared_window: tuple[ChatWindow, FakeAIClient]) -> FakeAIClient:
    return shared_window[1]


@pytest.fixture
def window(shared_window: tuple[ChatWindow, FakeAIClient]) -> ChatWindow:
    """La ventana compartida, devuelta a su estado inicial."""
    app, ai = shared_window
    pump(app, 0.3)  # Deja terminar lo que quedara pendiente de la prueba anterior.
    app._start_conversation()
    ai.messages.clear()
    ai.resets = 0
    app.callback_errors.clear()
    return app


def pump(app: ChatWindow, seconds: float = 0.6) -> None:
    """Procesa eventos de Tk durante un momento, como haría el bucle principal."""
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        app.update()
        time.sleep(0.01)


def entries(app: ChatWindow) -> list[object]:
    return list(app._transcript._entries)


def test_starts_with_the_welcome_entry(window: ChatWindow) -> None:
    pump(window, 0.4)
    assert [type(entry) for entry in entries(window)] == [BotEntry]
    assert window.callback_errors == []


def test_conversation_flow_updates_the_whole_window(window: ChatWindow, fake_ai: FakeAIClient) -> None:
    window._send("Pensum de Sistemas")
    assert not window._composer.enabled  # Se bloquea el envío mientras llega la respuesta.
    pump(window)

    assert [type(entry) for entry in entries(window)] == [BotEntry, UserEntry, BotEntry]
    assert window._composer.enabled
    assert window._rail._selected == "sistemas"
    assert window._context._title.cget("text") == "Ingeniería de Sistemas"

    window._send("¿Qué tan difícil es conseguir pasantías?")
    pump(window)
    assert len(entries(window)) == 5
    assert fake_ai.messages[0].endswith("¿Qué tan difícil es conseguir pasantías?")
    assert window.callback_errors == []


def test_new_conversation_clears_the_transcript(window: ChatWindow, fake_ai: FakeAIClient) -> None:
    window._send("Ingeniería Mecánica")
    pump(window)
    window._start_conversation()
    pump(window, 0.3)

    assert len(entries(window)) == 1
    assert window._rail._selected is None
    assert fake_ai.resets == 1
    assert window.callback_errors == []


def test_stale_replies_from_a_previous_conversation_are_dropped(window: ChatWindow) -> None:
    window._send("Ingeniería Mecánica")
    window._start_conversation()  # Se reinicia antes de que llegue la respuesta.
    pump(window)

    assert len(entries(window)) == 1
    assert window._replies.empty()  # La respuesta tardía se recibió y se descartó.
    assert window._rail._selected is None
    assert window._composer.enabled


def test_a_failure_while_showing_a_reply_does_not_freeze_the_window(
    window: ChatWindow, monkeypatch: pytest.MonkeyPatch
) -> None:
    def broken(_reply: object) -> None:
        raise RuntimeError("fallo simulado")

    monkeypatch.setattr(window._transcript, "add_reply", broken)
    window._send("Ingeniería Mecánica")
    pump(window)
    assert window._composer.enabled

    monkeypatch.undo()
    window._send("Pensum de Sistemas")
    pump(window)
    assert isinstance(entries(window)[-1], BotEntry)  # El sondeo de respuestas sigue vivo.


def test_dark_mode_toggle(window: ChatWindow) -> None:
    window._rail.toggle_dark_mode()
    pump(window, 0.3)
    assert ctk.get_appearance_mode() == "Dark"
    window._rail.toggle_dark_mode()
    pump(window, 0.2)
    assert ctk.get_appearance_mode() == "Light"
    assert window.callback_errors == []
