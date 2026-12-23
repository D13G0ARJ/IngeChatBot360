"""Franja superior del expediente: de qué carrera trata la conversación."""

from __future__ import annotations

import tkinter as tk

import customtkinter as ctk

from src.core.knowledge_base import Career
from src.gui import theme

_DEFAULT_TITLE = "Orientación académica"
_DEFAULT_DETAIL = "Elige una carrera del índice o escribe tu pregunta."


class ContextBar(ctk.CTkFrame):
    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, corner_radius=0, fg_color=theme.SURFACE)
        self._title = ctk.CTkLabel(
            self, text="", font=theme.font(17, "bold"), text_color=theme.TEXT, height=24
        )
        self._title.pack(anchor=tk.W, padx=theme.GUTTER, pady=(14, 0))
        self._detail = ctk.CTkLabel(
            self, text="", font=theme.font(12), text_color=theme.TEXT_MUTED, height=18
        )
        self._detail.pack(anchor=tk.W, padx=theme.GUTTER, pady=(0, 13))
        theme.hairline(self).pack(fill=tk.X, side=tk.BOTTOM)
        self.show_career(None)

    def show_career(self, career: Career | None) -> None:
        if career is None:
            self._title.configure(text=_DEFAULT_TITLE)
            self._detail.configure(text=_DEFAULT_DETAIL)
            return
        facts = [
            f"Régimen {career.regime.lower()}" if career.regime else "",
            career.duration,
            career.total_credits if len(career.total_credits) <= 12 else "",
        ]
        self._title.configure(text=career.name)
        self._detail.configure(text=", ".join(fact for fact in facts if fact) or _DEFAULT_DETAIL)
