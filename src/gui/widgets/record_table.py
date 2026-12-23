"""Tabla de expediente: bloques con código, descripción y valor en columnas fijas."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Iterable, Sequence

import customtkinter as ctk

from src.core.models import RecordSection
from src.gui import theme

_CELL_PADDING = 14
_COLUMN_GAP = 18


class RecordTable(ctk.CTkFrame):
    """Un marco con un bloque por sección; las columnas no se mueven entre filas."""

    def __init__(
        self, master: tk.Misc, sections: Sequence[RecordSection], headers: Sequence[str] = ()
    ) -> None:
        super().__init__(
            master,
            fg_color=theme.SURFACE,
            corner_radius=theme.RADIUS,
            border_width=1,
            border_color=theme.LINE,
        )
        self._font = theme.font(13)
        show_headers = len(headers) == 3
        # Las columnas de código y de valor miden lo mismo en todos los bloques.
        self._code_width = self._widest(row.code for section in sections for row in section.rows)
        self._value_width = self._widest(row.value for section in sections for row in section.rows)
        if show_headers:
            self._add_headers(headers)
        for index, section in enumerate(sections):
            if index or show_headers:
                theme.hairline(self).pack(fill=tk.X, padx=1)
            self._add_section(section)

    def _add_headers(self, headers: Sequence[str]) -> None:
        """Fila que nombra las columnas: código, descripción y valor."""
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill=tk.X, padx=_CELL_PADDING, pady=(10, 8))
        code, label, value = (
            ctk.CTkLabel(row, text=text, font=theme.font(11, "bold"), text_color=theme.TEXT_MUTED, height=16)
            for text in headers
        )
        code.configure(width=self._code_width, anchor=tk.W)
        code.pack(side=tk.LEFT, padx=(0, _COLUMN_GAP))
        value.pack(side=tk.RIGHT)
        label.pack(side=tk.LEFT)

    def _add_section(self, section: RecordSection) -> None:
        rows = section.rows
        head = ctk.CTkFrame(self, fg_color="transparent")
        # Un bloque sin filas (p. ej. el total) es solo su línea de título.
        head.pack(fill=tk.X, padx=_CELL_PADDING, pady=(10, 2 if rows else 10))
        self._heading(head, section.title).pack(side=tk.LEFT)
        if section.summary:
            self._heading(head, section.summary).pack(side=tk.RIGHT)
        if not rows:
            return

        # Cada columna es una sola etiqueta multilínea con la misma fuente:
        # las filas quedan alineadas y el bloque cuesta tres widgets, no tres por fila.
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill=tk.X, padx=_CELL_PADDING, pady=(0, 10))
        if any(row.code for row in rows):
            codes = self._column(body, [row.code for row in rows], tk.LEFT, self._code_width)
            codes.pack(side=tk.LEFT, anchor=tk.N, padx=(0, _COLUMN_GAP))
        if any(row.value for row in rows):
            values = self._column(body, [row.value for row in rows], tk.RIGHT, self._value_width)
            values.pack(side=tk.RIGHT, anchor=tk.N, padx=(_COLUMN_GAP, 0))
        self._column(body, [row.label for row in rows], tk.LEFT).pack(side=tk.LEFT, anchor=tk.N)

    @staticmethod
    def _heading(master: tk.Misc, text: str) -> ctk.CTkLabel:
        return ctk.CTkLabel(master, text=text, font=theme.font(12, "bold"), text_color=theme.TEXT, height=18)

    def _widest(self, texts: Iterable[str]) -> int:
        return max((self._font.measure(text) for text in texts), default=0)

    def _column(self, master: tk.Misc, lines: list[str], justify: str, width: int = 0) -> ctk.CTkLabel:
        return ctk.CTkLabel(
            master,
            text="\n".join(lines),
            font=self._font,
            width=width,
            text_color=theme.TEXT,
            justify=justify,
            anchor=tk.NE if justify == tk.RIGHT else tk.NW,
        )
