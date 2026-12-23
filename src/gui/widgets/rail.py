"""Franja institucional: identidad, índice de carreras y controles globales."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable, Sequence

import customtkinter as ctk

from src.core.knowledge_base import Career
from src.core.models import Suggestion
from src.gui import theme
from src.gui.assets import Assets

_PADDING = 20
_ITEM_HEIGHT = 36


def _letterhead(place: str) -> str:
    """«UNEFA, Núcleo Miranda» y la sede en una segunda línea."""
    first, _, rest = place.partition(", ")
    return "\n".join(line for line in (f"UNEFA, {first}" if first else "UNEFA", rest) if line)


class Rail(ctk.CTkFrame):
    """Columna fija. Permanece mientras cambia el contenido del expediente."""

    def __init__(
        self,
        master: tk.Misc,
        assets: Assets,
        careers: Sequence[Career],
        shortcuts: Sequence[Suggestion],
        *,
        place: str,
        on_select_career: Callable[[Career], None],
        on_shortcut: Callable[[str], None],
        on_new_chat: Callable[[], None],
        on_toggle_dark_mode: Callable[[bool], None],
    ) -> None:
        super().__init__(master, width=theme.RAIL_WIDTH, corner_radius=0, fg_color=theme.RAIL)
        self.pack_propagate(False)
        self._on_toggle_dark_mode = on_toggle_dark_mode
        self._items: dict[str, ctk.CTkButton] = {}
        self._selected: str | None = None

        self._build_identity(assets, place)
        self._build_index(careers, shortcuts, on_select_career, on_shortcut)
        self._build_controls(on_new_chat)

    # ------------------------------------------------------------------ API

    def select_career(self, key: str | None) -> None:
        """Marca en el índice la carrera de la que trata la conversación."""
        if key == self._selected:
            return
        for item_key, button in self._items.items():
            active = item_key == key
            button.configure(
                fg_color=theme.RAIL_SELECTED if active else "transparent",
                font=theme.font(13, "bold" if active else "normal"),
            )
        self._selected = key

    def set_ai_status(self, *, online: bool, text: str) -> None:
        self._status_dot.configure(fg_color=theme.STATUS_OK if online else theme.STATUS_OFF)
        self._status_text.configure(text=text)

    def toggle_dark_mode(self) -> None:
        self._dark_mode.toggle()

    # ------------------------------------------------------- Construcción

    def _build_identity(self, assets: Assets, place: str) -> None:
        """Membrete: el escudo junto al nombre y la sede, como en un documento oficial."""
        block = ctk.CTkFrame(self, fg_color="transparent")
        block.pack(fill=tk.X, padx=_PADDING, pady=(24, 20))
        if assets.logo is not None:
            ctk.CTkLabel(block, image=assets.logo, text="").pack(side=tk.LEFT, anchor=tk.N, padx=(0, 12))
        lines = ctk.CTkFrame(block, fg_color="transparent")
        lines.pack(side=tk.LEFT, anchor=tk.N)
        ctk.CTkLabel(
            lines, text="IngeChat 360°", font=theme.font(19, "bold"), text_color=theme.RAIL_TEXT, height=26
        ).pack(anchor=tk.W)
        ctk.CTkLabel(
            lines,
            text=_letterhead(place),
            font=theme.font(12),
            text_color=theme.RAIL_TEXT_MUTED,
            justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(2, 0))
        theme.hairline(self, theme.RAIL_LINE).pack(fill=tk.X, padx=_PADDING)

    def _build_index(
        self,
        careers: Sequence[Career],
        shortcuts: Sequence[Suggestion],
        on_select_career: Callable[[Career], None],
        on_shortcut: Callable[[str], None],
    ) -> None:
        self._group_label("Carreras").pack(anchor=tk.W, padx=_PADDING, pady=(18, 6))
        for career in careers:
            button = self._item(career.name, lambda c=career: on_select_career(c))
            button.pack(fill=tk.X, padx=10, pady=1)
            self._items[career.key] = button

        if shortcuts:
            self._group_label("Admisión").pack(anchor=tk.W, padx=_PADDING, pady=(18, 6))
        for shortcut in shortcuts:
            item = self._item(shortcut.label, lambda s=shortcut: on_shortcut(s.message))
            item.pack(fill=tk.X, padx=10, pady=1)

    def _build_controls(self, on_new_chat: Callable[[], None]) -> None:
        ctk.CTkButton(
            self,
            text="Nueva conversación",
            command=on_new_chat,
            font=theme.font(13, "bold"),
            height=38,
            corner_radius=theme.RADIUS,
            fg_color="transparent",
            hover_color=theme.RAIL_HOVER,
            text_color=theme.RAIL_TEXT,
            border_width=1,
            border_color=theme.RAIL_TEXT_MUTED,
        ).pack(side=tk.BOTTOM, fill=tk.X, padx=_PADDING, pady=(12, 22))

        self._dark_mode = ctk.CTkSwitch(
            self,
            text="Modo oscuro",
            command=lambda: self._on_toggle_dark_mode(bool(self._dark_mode.get())),
            font=theme.font(13),
            text_color=theme.RAIL_TEXT,
            fg_color=theme.RAIL_LINE,
            progress_color=theme.ACCENT_HOVER,
            button_color=theme.RAIL_TEXT,
            button_hover_color=theme.RAIL_TEXT_MUTED,
        )
        self._dark_mode.pack(side=tk.BOTTOM, anchor=tk.W, padx=_PADDING, pady=(12, 0))

        status = ctk.CTkFrame(self, fg_color="transparent")
        status.pack(side=tk.BOTTOM, fill=tk.X, padx=_PADDING, pady=(14, 0))
        self._status_dot = theme.dot(status, theme.STATUS_OFF)
        self._status_dot.pack(side=tk.LEFT)
        self._status_text = ctk.CTkLabel(
            status, text="", font=theme.font(12), text_color=theme.RAIL_TEXT_MUTED, height=18
        )
        self._status_text.pack(side=tk.LEFT, padx=(8, 0))
        theme.hairline(self, theme.RAIL_LINE).pack(side=tk.BOTTOM, fill=tk.X, padx=_PADDING)

    def _group_label(self, text: str) -> ctk.CTkLabel:
        return ctk.CTkLabel(
            self, text=text, font=theme.font(11, "bold"), text_color=theme.RAIL_TEXT_MUTED, height=16
        )

    def _item(self, text: str, command: Callable[[], None]) -> ctk.CTkButton:
        return ctk.CTkButton(
            self,
            text=text,
            command=command,
            anchor=tk.W,
            font=theme.font(13),
            height=_ITEM_HEIGHT,
            corner_radius=theme.RADIUS,
            fg_color="transparent",
            hover_color=theme.RAIL_HOVER,
            text_color=theme.RAIL_TEXT,
        )
