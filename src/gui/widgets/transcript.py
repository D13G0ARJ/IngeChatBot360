"""Expediente de la conversación: lista desplazable de asientos."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable, Sequence

import customtkinter as ctk

from src.core.models import BotReply, Suggestion
from src.gui import theme
from src.gui.assets import Assets
from src.gui.widgets.entries import BODY_INDENT, BotEntry, UserEntry, _Entry
from src.gui.widgets.quick_replies import QuickReplies
from src.gui.widgets.skeleton import Skeleton

_SCROLLBAR_ALLOWANCE = 34
_LEFT_PADDING = theme.GUTTER - 6  # El marco desplazable ya aporta 6 px de margen.


class Transcript(ctk.CTkScrollableFrame):
    """Muestra los asientos, el marcador de carga y las sugerencias al final."""

    def __init__(self, master: tk.Misc, assets: Assets, on_quick_reply: Callable[[str], None]) -> None:
        super().__init__(
            master,
            fg_color=theme.PAPER,
            corner_radius=0,
            scrollbar_button_color=theme.LINE,
            scrollbar_button_hover_color=theme.DISABLED,
        )
        self._assets = assets
        self._entries: list[_Entry] = []
        self._latest: _Entry | None = None
        self._measure = theme.MEASURE_MAX
        self._skeleton = Skeleton(self, assets.bot_avatar)
        self._quick_replies = QuickReplies(self, on_quick_reply)
        self._parent_canvas.bind("<Configure>", self._on_resize, add="+")

    # ------------------------------------------------------------------ API

    def add_reply(self, reply: BotReply) -> None:
        self._add(BotEntry(self, reply, self._assets.bot_avatar, self._measure))

    def add_user_message(self, text: str) -> None:
        self._add(UserEntry(self, text, self._measure))

    def show_loading(self) -> None:
        self._hide_footer()
        self._skeleton.pack(anchor=tk.W, padx=_LEFT_PADDING, pady=(22, 0))
        self._skeleton.start()
        self.scroll_to_latest()

    def hide_loading(self) -> None:
        self._skeleton.stop()
        self._skeleton.pack_forget()

    def show_quick_replies(self, choices: Sequence[Suggestion]) -> None:
        self._quick_replies.pack_forget()
        if not choices:
            return
        self._quick_replies.set_available_width(self._measure)
        self._quick_replies.set_choices(choices)
        self._quick_replies.pack(anchor=tk.W, padx=(_LEFT_PADDING + BODY_INDENT, 0), pady=(14, 0))
        self.scroll_to_latest()

    def clear(self) -> None:
        self._hide_footer()
        for entry in self._entries:
            entry.destroy()
        self._entries.clear()
        self._latest = None
        self._parent_canvas.yview_moveto(0.0)

    def scroll_to_latest(self) -> None:
        """Muestra lo último; si el asiento no cabe en pantalla, lo deja ver desde su inicio."""
        # El área desplazable se recalcula tras el siguiente ciclo de dibujo.
        self.after(30, self._reveal_latest)
        self.after(170, self._reveal_latest)

    # ----------------------------------------------------------- Internos

    def _add(self, entry: _Entry) -> None:
        self._hide_footer()
        entry.pack(anchor=tk.W, padx=_LEFT_PADDING, pady=(entry._gap_above, 0))
        self._entries.append(entry)
        self._latest = entry
        entry.slide_in()
        self.scroll_to_latest()

    def _hide_footer(self) -> None:
        self.hide_loading()
        self._quick_replies.pack_forget()

    def _reveal_latest(self) -> None:
        if not self.winfo_exists():
            return
        canvas = self._parent_canvas
        canvas.update_idletasks()
        content_height = self.winfo_height()
        viewport_height = canvas.winfo_height()
        if content_height <= viewport_height:
            canvas.yview_moveto(0.0)
            return
        latest = self._latest
        if latest is not None and latest.winfo_exists():
            top = latest.winfo_y()
            if content_height - top > viewport_height:
                canvas.yview_moveto(max(0, top - 12) / content_height)
                return
        canvas.yview_moveto(1.0)

    def _on_resize(self, event: tk.Event) -> None:
        logical_width = int(event.width / self._get_widget_scaling())
        available = logical_width - theme.GUTTER * 2 - BODY_INDENT - _SCROLLBAR_ALLOWANCE
        measure = max(theme.MEASURE_MIN, min(theme.MEASURE_MAX, available))
        if abs(measure - self._measure) < 8:
            return
        self._measure = measure
        for entry in self._entries:
            entry.set_measure(measure)
        self._quick_replies.set_available_width(measure)
