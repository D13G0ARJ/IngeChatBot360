"""Ventana principal: conecta los componentes visuales con el servicio del chatbot."""

from __future__ import annotations

import logging
import queue
import threading
import tkinter as tk

import customtkinter as ctk
from PIL import ImageTk

from src.config import Settings
from src.core.chatbot import ChatbotService
from src.core.models import BotReply, ReplySource
from src.gui import theme
from src.gui.assets import Assets
from src.gui.widgets.composer import Composer
from src.gui.widgets.context_bar import ContextBar
from src.gui.widgets.rail import Rail
from src.gui.widgets.transcript import Transcript

logger = logging.getLogger(__name__)

_POLL_INTERVAL_MS = 60
_SUGGESTIONS_DELAY_MS = 220
_UNEXPECTED_ERROR = "Ocurrió un error inesperado al procesar tu mensaje. Inténtalo de nuevo."


class ChatWindow(ctk.CTk):
    """Ventana del chat. Las respuestas se calculan en un hilo aparte para no congelar la UI."""

    def __init__(self, chatbot: ChatbotService, settings: Settings) -> None:
        ctk.set_appearance_mode("light")
        super().__init__(fg_color=theme.PAPER)
        self._chatbot = chatbot
        self._careers = {career.key: career for career in chatbot.careers}
        self._assets = Assets(settings.images_dir)
        # Cada conversación tiene un número; las respuestas de una anterior se descartan.
        self._conversation_id = 0
        self._replies: queue.Queue[tuple[int, BotReply]] = queue.Queue()
        self._suggestions_job: str | None = None

        self._configure_window()
        self._build_layout()
        self._show_ai_status(healthy=True)
        self._start_conversation()
        self.after(_POLL_INTERVAL_MS, self._poll_replies)

    # ------------------------------------------------------- Construcción

    def _configure_window(self) -> None:
        self.title("IngeChat 360° - UNEFA")
        width, height = theme.WINDOW_SIZE
        x = max(0, (self.winfo_screenwidth() - width) // 2)
        y = max(0, (self.winfo_screenheight() - height) // 3)
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.minsize(*theme.WINDOW_MIN_SIZE)
        self.bind("<Control-n>", lambda _event: self._start_conversation())
        self.bind("<Control-d>", lambda _event: self._rail.toggle_dark_mode())
        icon = self._assets.window_icon()
        if icon is not None:
            self._icon = ImageTk.PhotoImage(icon)  # Se guarda la referencia para que no se libere.
            self.after(250, lambda: self.iconphoto(True, self._icon))

    def _build_layout(self) -> None:
        self._rail = Rail(
            self,
            self._assets,
            self._chatbot.careers,
            self._chatbot.admission_shortcuts,
            place=self._chatbot.institution.place,
            on_select_career=lambda career: self._send(career.name),
            on_shortcut=self._send,
            on_new_chat=self._start_conversation,
            on_toggle_dark_mode=self._set_dark_mode,
        )
        self._rail.pack(side=tk.LEFT, fill=tk.Y)
        theme.hairline(self, theme.RAIL_LINE, vertical=True).pack(side=tk.LEFT, fill=tk.Y)

        self._context = ContextBar(self)
        self._context.pack(side=tk.TOP, fill=tk.X)
        self._composer = Composer(self, self._assets, on_submit=self._send)
        self._composer.pack(side=tk.BOTTOM, fill=tk.X)
        self._transcript = Transcript(self, self._assets, on_quick_reply=self._send)
        self._transcript.pack(fill=tk.BOTH, expand=True)

    # -------------------------------------------------------- Conversación

    def _start_conversation(self) -> None:
        self._conversation_id += 1
        self._cancel_pending_suggestions()
        self._chatbot.reset()
        self._transcript.clear()
        self._composer.set_enabled(True)
        self._show_career(None)
        self._show_reply(self._chatbot.welcome())
        self._composer.focus_input()

    def _send(self, text: str) -> None:
        if not self._composer.enabled:  # Ya hay una respuesta en camino.
            return
        self._cancel_pending_suggestions()
        self._transcript.add_user_message(text)
        self._transcript.show_loading()
        self._composer.set_enabled(False)
        threading.Thread(target=self._compute_reply, args=(self._conversation_id, text), daemon=True).start()

    def _compute_reply(self, conversation_id: int, text: str) -> None:
        """Se ejecuta en un hilo secundario: no debe tocar ningún widget."""
        try:
            reply = self._chatbot.reply(text)
        except Exception:
            logger.exception("Error inesperado al generar la respuesta.")
            reply = BotReply(_UNEXPECTED_ERROR, source=ReplySource.FALLBACK)
        self._replies.put((conversation_id, reply))

    def _poll_replies(self) -> None:
        try:
            while True:
                conversation_id, reply = self._replies.get_nowait()
                if conversation_id != self._conversation_id:
                    continue  # Respuesta de una conversación ya cerrada.
                self._transcript.hide_loading()
                self._composer.set_enabled(True)
                try:
                    self._show_reply(reply)
                except Exception:
                    logger.exception("No se pudo mostrar la respuesta.")
        except queue.Empty:
            pass
        finally:
            # Pase lo que pase, el sondeo continúa: si se detuviera, la ventana dejaría de responder.
            self.after(_POLL_INTERVAL_MS, self._poll_replies)

    def _show_reply(self, reply: BotReply) -> None:
        self._transcript.add_reply(reply)
        if reply.career_key:
            self._show_career(reply.career_key)
        if reply.source is ReplySource.AI:
            self._show_ai_status(healthy=True)
        elif reply.source is ReplySource.FALLBACK:
            self._show_ai_status(healthy=False)
        if reply.suggestions:
            self._suggestions_job = self.after(
                _SUGGESTIONS_DELAY_MS, self._transcript.show_quick_replies, reply.suggestions
            )

    def _cancel_pending_suggestions(self) -> None:
        if self._suggestions_job is not None:
            self.after_cancel(self._suggestions_job)
            self._suggestions_job = None

    # ------------------------------------------------------------- Estado

    def _show_career(self, key: str | None) -> None:
        self._rail.select_career(key)
        self._context.show_career(self._careers.get(key or ""))

    def _show_ai_status(self, *, healthy: bool) -> None:
        if not self._chatbot.ai_enabled:
            self._rail.set_ai_status(online=False, text="Solo datos de la sede")
        elif healthy:
            self._rail.set_ai_status(online=True, text="IA disponible")
        else:
            self._rail.set_ai_status(online=False, text="IA no disponible")

    @staticmethod
    def _set_dark_mode(enabled: bool) -> None:
        ctk.set_appearance_mode("dark" if enabled else "light")
