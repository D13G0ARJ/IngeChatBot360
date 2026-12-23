"""Siguientes pasos sugeridos; se acomodan en varias filas según el ancho."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable, Sequence

import customtkinter as ctk

from src.core.models import Suggestion
from src.gui import theme

_HEIGHT = 32
_TEXT_PADDING = 28  # Espacio interno a los lados del texto.
_GAP = 8


class QuickReplies(ctk.CTkFrame):
    """Botones de contorno; al pulsar uno se invoca ``on_select`` con su texto."""

    def __init__(self, master: tk.Misc, on_select: Callable[[str], None]) -> None:
        super().__init__(master, fg_color="transparent")
        self._on_select = on_select
        self._choices: tuple[Suggestion, ...] = ()
        self._font = theme.font(12, "bold")
        self._available_width = 0

    def set_choices(self, choices: Sequence[Suggestion]) -> None:
        self._choices = tuple(choices)
        self._render()

    def set_available_width(self, width: int) -> None:
        """Ancho lógico disponible; al cambiar se redistribuyen los botones."""
        if width != self._available_width:
            self._available_width = width
            if self._choices:
                self._render()

    def _render(self) -> None:
        for child in self.winfo_children():
            child.destroy()
        for row_choices in self._split_into_rows():
            row = ctk.CTkFrame(self, fg_color="transparent")
            row.pack(anchor=tk.W, pady=(0, _GAP))
            for choice in row_choices:
                self._button(row, choice).pack(side=tk.LEFT, padx=(0, _GAP))

    def _split_into_rows(self) -> list[list[Suggestion]]:
        rows: list[list[Suggestion]] = []
        used = 0
        for choice in self._choices:
            width = self._font.measure(choice.label) + _TEXT_PADDING + _GAP
            if rows and (self._available_width <= 0 or used + width <= self._available_width):
                rows[-1].append(choice)
            else:
                rows.append([choice])
                used = 0
            used += width
        return rows

    def _button(self, master: tk.Misc, choice: Suggestion) -> ctk.CTkButton:
        return ctk.CTkButton(
            master,
            text=choice.label,
            font=self._font,
            height=_HEIGHT,
            width=self._font.measure(choice.label) + _TEXT_PADDING,
            corner_radius=theme.RADIUS,
            fg_color=theme.SURFACE,
            hover_color=theme.SURFACE_TINT,
            text_color=theme.ACCENT_TEXT,
            border_width=1,
            border_color=theme.LINE_STRONG,
            command=lambda: self._on_select(choice.message),
        )
