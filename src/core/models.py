"""Modelos de datos compartidos por el núcleo y la interfaz."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ReplySource(Enum):
    """Origen de una respuesta del chatbot."""

    LOCAL = "local"  # Base de conocimiento local (JSON).
    AI = "ai"  # Modelo generativo.
    FALLBACK = "fallback"  # La IA no estaba disponible o falló.


@dataclass(frozen=True)
class RecordRow:
    """Fila de una tabla: código opcional, descripción y valor opcional."""

    label: str
    code: str = ""
    value: str = ""


@dataclass(frozen=True)
class RecordSection:
    """Bloque tabular de una respuesta, p. ej. un semestre del pensum."""

    title: str
    rows: tuple[RecordRow, ...]
    summary: str = ""  # Dato de cierre del bloque, p. ej. "24 UC".


@dataclass(frozen=True)
class Suggestion:
    """Siguiente paso sugerido: lo que se muestra y lo que se envía al pulsarlo."""

    label: str
    message: str = ""

    def __post_init__(self) -> None:
        if not self.message:
            object.__setattr__(self, "message", self.label)


@dataclass(frozen=True)
class BotReply:
    """Respuesta lista para mostrarse al usuario."""

    text: str
    suggestions: tuple[Suggestion, ...] = ()
    source: ReplySource = ReplySource.LOCAL
    career_key: str | None = None  # Carrera sobre la que trata la respuesta.
    title: str = ""
    sections: tuple[RecordSection, ...] = ()
    footnote: str = ""
    column_headers: tuple[str, ...] = ()  # Encabezados (código, descripción, valor) de las tablas.
    estimated: bool = False  # Los datos locales usados son un resumen sin verificar.

    def plain_text(self) -> str:
        """Toda la respuesta como texto plano (para copiar o registrar)."""
        blocks = [self.title, self.text]
        for section in self.sections:
            lines = [f"{section.title} ({section.summary})" if section.summary else section.title]
            for row in section.rows:
                parts = [part for part in (row.code, row.label, row.value) if part]
                lines.append("  ".join(parts))
            blocks.append("\n".join(lines))
        blocks.append(self.footnote)
        return "\n\n".join(block for block in blocks if block)
