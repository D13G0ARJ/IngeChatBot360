"""Asientos del expediente: respuestas del asistente y mensajes de la persona."""

from __future__ import annotations

import tkinter as tk

import customtkinter as ctk

from src.core.models import BotReply, ReplySource
from src.gui import theme
from src.gui.widgets.record_table import RecordTable

_AVATAR_GAP = 12
BODY_INDENT = theme.AVATAR_SIZE + _AVATAR_GAP  # Sangría del texto respecto al avatar.

_ORIGIN_WIDTH = 230  # Espacio reservado al origen, a la derecha del título.


def _origin(reply: BotReply) -> tuple[str, str | theme.Color | None]:
    """Texto que declara de dónde sale la respuesta y el color de su punto de estado."""
    if reply.source is ReplySource.AI:
        return "Respuesta generada por IA", theme.ACCENT
    if reply.source is ReplySource.FALLBACK:
        return "IA no disponible, datos de la sede", theme.STATUS_OFF
    if reply.estimated:
        return "Resumen estimado, sin verificar", theme.STATUS_OFF
    return "Datos de la sede", None


_SLIDE_DISTANCE = 18
_SLIDE_STEPS = 6
_SLIDE_INTERVAL_MS = 16


class _Entry(ctk.CTkFrame):
    """Base común: ancho de lectura fijo, menú para copiar y entrada animada."""

    def __init__(self, master: tk.Misc, measure: int, copy_text: str) -> None:
        super().__init__(master, fg_color="transparent")
        self._copy_text = copy_text
        # Un separador invisible fija el ancho de la columna de lectura.
        self._ruler = ctk.CTkFrame(self, height=1, width=measure + BODY_INDENT, fg_color="transparent")
        self._ruler.pack(anchor=tk.W)
        self._menu = tk.Menu(self, tearoff=False)
        self._menu.add_command(label="Copiar", command=self._copy)

    def set_measure(self, measure: int) -> None:
        self._ruler.configure(width=measure + BODY_INDENT)

    def slide_in(self, steps_left: int = _SLIDE_STEPS) -> None:
        """Entrada breve: el asiento sube a su sitio al aparecer."""
        if not self.winfo_exists() or not self.winfo_manager():
            return
        offset = round(_SLIDE_DISTANCE * steps_left / _SLIDE_STEPS)
        self.pack_configure(pady=(self._gap_above + offset, 0))
        if steps_left > 0:
            self.after(_SLIDE_INTERVAL_MS, self.slide_in, steps_left - 1)

    _gap_above = 0

    def _enable_copy(self, *widgets: tk.Misc) -> None:
        for widget in widgets:
            widget.bind("<Button-3>", lambda event: self._menu.tk_popup(event.x_root, event.y_root))

    def _copy(self) -> None:
        self.clipboard_clear()
        self.clipboard_append(self._copy_text)


class BotEntry(_Entry):
    """Respuesta del asistente: título, origen declarado, texto, tablas y nota al pie."""

    _gap_above = 22

    def __init__(self, master: tk.Misc, reply: BotReply, avatar: ctk.CTkImage, measure: int) -> None:
        super().__init__(master, measure, reply.plain_text())
        self._wrapped: list[tuple[ctk.CTkLabel, int]] = []  # Etiqueta y ancho que cede a su vecino.

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill=tk.X)
        ctk.CTkLabel(row, image=avatar, text="", width=theme.AVATAR_SIZE).pack(side=tk.LEFT, anchor=tk.N)
        body = ctk.CTkFrame(row, fg_color="transparent")
        body.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(_AVATAR_GAP, 0))

        # El título abre el asiento y su origen queda declarado en la misma línea, al margen.
        head = ctk.CTkFrame(body, fg_color="transparent")
        head.pack(fill=tk.X)
        origin_text, dot_color = _origin(reply)
        origin = ctk.CTkFrame(head, fg_color="transparent")
        origin.pack(side=tk.RIGHT if reply.title else tk.LEFT, anchor=tk.N, pady=(2, 0))
        if dot_color is not None:
            theme.dot(origin, dot_color).pack(side=tk.LEFT, padx=(0, 7))
        ctk.CTkLabel(
            origin, text=origin_text, font=theme.font(12), text_color=theme.TEXT_MUTED, height=18
        ).pack(side=tk.LEFT)
        if reply.title:
            title = self._text(head, reply.title, measure, theme.font(15, "bold"), theme.TEXT, _ORIGIN_WIDTH)
            title.pack(side=tk.LEFT, anchor=tk.N)

        if reply.text:
            self._text(body, reply.text, measure, theme.font(13), theme.TEXT).pack(anchor=tk.W, pady=(6, 0))
        if reply.sections:
            RecordTable(body, reply.sections, reply.column_headers).pack(fill=tk.X, pady=(12, 0))
        if reply.footnote:
            footnote = self._text(body, reply.footnote, measure, theme.font(12), theme.TEXT_MUTED)
            footnote.pack(anchor=tk.W, pady=(10, 0))

    def set_measure(self, measure: int) -> None:
        super().set_measure(measure)
        for label, reserved in self._wrapped:
            label.configure(wraplength=measure - reserved)

    def _text(
        self,
        master: tk.Misc,
        text: str,
        measure: int,
        font: ctk.CTkFont,
        color: theme.Color,
        reserved: int = 0,
    ) -> ctk.CTkLabel:
        label = ctk.CTkLabel(
            master,
            text=text,
            font=font,
            text_color=color,
            justify=tk.LEFT,
            anchor=tk.W,
            wraplength=measure - reserved,
        )
        self._wrapped.append((label, reserved))
        self._enable_copy(label)
        return label


class UserEntry(_Entry):
    """Mensaje de la persona: nota sobria al margen derecho (el azul se reserva a las acciones)."""

    _gap_above = 26
    _INNER_PADDING = 14

    def __init__(self, master: tk.Misc, text: str, measure: int) -> None:
        super().__init__(master, measure, text)
        block = ctk.CTkFrame(
            self,
            fg_color=theme.SURFACE_TINT,
            corner_radius=theme.RADIUS,
            border_width=1,
            border_color=theme.LINE,
        )
        block.pack(anchor=tk.E)
        self._label = ctk.CTkLabel(
            block,
            text=text,
            font=theme.font(13),
            text_color=theme.TEXT,
            justify=tk.LEFT,
            anchor=tk.W,
            wraplength=self._wrap(measure),
        )
        self._label.pack(padx=self._INNER_PADDING, pady=8)
        self._enable_copy(block, self._label)

    def set_measure(self, measure: int) -> None:
        super().set_measure(measure)
        self._label.configure(wraplength=self._wrap(measure))

    @staticmethod
    def _wrap(measure: int) -> int:
        return int(measure * 0.78)
