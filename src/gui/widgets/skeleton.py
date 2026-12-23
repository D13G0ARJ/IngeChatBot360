"""Marcador de carga con la forma de un asiento mientras llega la respuesta."""

from __future__ import annotations

import tkinter as tk

import customtkinter as ctk

from src.gui import theme

_PULSE_INTERVAL_MS = 420
_BAR_WIDTHS = (300, 210, 250)
_BAR_HEIGHT = 10


class Skeleton(ctk.CTkFrame):
    def __init__(self, master: tk.Misc, avatar: ctk.CTkImage) -> None:
        super().__init__(master, fg_color="transparent")
        self._job: str | None = None
        ctk.CTkLabel(self, image=avatar, text="", width=theme.AVATAR_SIZE).pack(side=tk.LEFT, anchor=tk.N)
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(side=tk.LEFT, padx=(12, 0))
        ctk.CTkLabel(
            body,
            text="IngeChat 360° está consultando",
            font=theme.font(12),
            text_color=theme.TEXT_MUTED,
            height=18,
        ).pack(anchor=tk.W)
        self._bars = [
            ctk.CTkFrame(
                body, width=width, height=_BAR_HEIGHT, corner_radius=_BAR_HEIGHT // 2, fg_color=theme.SKELETON
            )
            for width in _BAR_WIDTHS
        ]
        for bar in self._bars:
            bar.pack(anchor=tk.W, pady=(10, 0))

    def start(self) -> None:
        if self._job is None:
            self._pulse(0)

    def stop(self) -> None:
        if self._job is not None:
            self.after_cancel(self._job)
            self._job = None

    def _pulse(self, active: int) -> None:
        for index, bar in enumerate(self._bars):
            bar.configure(fg_color=theme.SKELETON_PULSE if index == active else theme.SKELETON)
        self._job = self.after(_PULSE_INTERVAL_MS, self._pulse, (active + 1) % len(self._bars))
