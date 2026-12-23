"""Campo inferior para escribir y enviar preguntas."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable

import customtkinter as ctk

from src.gui import theme
from src.gui.assets import Assets

MAX_MESSAGE_LENGTH = 1000
_NOTICE = "La información es orientativa. Confírmala en los canales oficiales de la UNEFA."


class Composer(ctk.CTkFrame):
    """Enter envía. Mientras se espera una respuesta se puede seguir escribiendo."""

    def __init__(self, master: tk.Misc, assets: Assets, on_submit: Callable[[str], None]) -> None:
        super().__init__(master, corner_radius=0, fg_color=theme.PAPER)
        self._on_submit = on_submit
        self._enabled = True
        theme.hairline(self).pack(fill=tk.X)

        self._field = ctk.CTkFrame(
            self,
            fg_color=theme.SURFACE,
            corner_radius=theme.RADIUS,
            border_width=1,
            border_color=theme.LINE_STRONG,
        )
        self._field.pack(fill=tk.X, padx=theme.GUTTER, pady=(16, 0))

        self._send = ctk.CTkButton(
            self._field,
            text="",
            image=assets.send_icon,
            width=36,
            height=36,
            corner_radius=theme.RADIUS - 2,
            fg_color=theme.ACCENT,
            hover_color=theme.ACCENT_HOVER,
            command=self._submit,
        )
        self._send.pack(side=tk.RIGHT, padx=(0, 6), pady=6)

        self._entry = ctk.CTkEntry(
            self._field,
            placeholder_text="Escribe tu pregunta",
            font=theme.font(13),
            height=36,
            border_width=0,
            corner_radius=theme.RADIUS - 2,
            fg_color=theme.SURFACE,
            text_color=theme.TEXT,
            placeholder_text_color=theme.TEXT_MUTED,
        )
        self._entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 6), pady=6)
        self._entry.bind("<Return>", self._submit)
        self._entry.bind("<KP_Enter>", self._submit)
        self._entry.bind("<FocusIn>", lambda _e: self._field.configure(border_color=theme.ACCENT), add="+")
        self._entry.bind(
            "<FocusOut>", lambda _e: self._field.configure(border_color=theme.LINE_STRONG), add="+"
        )

        ctk.CTkLabel(self, text=_NOTICE, font=theme.font(11), text_color=theme.TEXT_MUTED, height=16).pack(
            anchor=tk.W, padx=theme.GUTTER, pady=(8, 12)
        )

    @property
    def enabled(self) -> bool:
        return self._enabled

    def set_enabled(self, enabled: bool) -> None:
        """Bloquea el envío mientras llega la respuesta anterior."""
        self._enabled = enabled
        self._send.configure(
            state=tk.NORMAL if enabled else tk.DISABLED,
            fg_color=theme.ACCENT if enabled else theme.DISABLED,
        )

    def focus_input(self) -> None:
        self._entry.focus_set()

    def _submit(self, _event: tk.Event | None = None) -> None:
        text = self._entry.get().strip()[:MAX_MESSAGE_LENGTH]
        if not self._enabled or not text:
            return
        self._entry.delete(0, tk.END)
        self._on_submit(text)
