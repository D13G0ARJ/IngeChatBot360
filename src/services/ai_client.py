"""Contrato que debe cumplir cualquier proveedor de IA conversacional."""

from __future__ import annotations

from typing import Protocol


class AIClientError(Exception):
    """Fallo al consultar la IA. ``user_message`` es apto para mostrarse al usuario."""

    def __init__(self, user_message: str, *, detail: str = "") -> None:
        super().__init__(detail or user_message)
        self.user_message = user_message


class AIClient(Protocol):
    """Sesión de chat con memoria de la conversación."""

    def send(self, message: str) -> str:
        """Envía un mensaje y devuelve la respuesta. Lanza ``AIClientError`` si falla."""
        ...

    def reset(self) -> None:
        """Olvida la conversación actual."""
        ...
