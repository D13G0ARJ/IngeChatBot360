"""Sistema de diseño «Expediente académico»: colores, tipografía y medidas.

Cada color es un par ``(claro, oscuro)``; CustomTkinter elige el adecuado y
actualiza los widgets al cambiar de modo. Reglas del sistema:

* Un solo acento (azul UNEFA), reservado a acciones, selección y estado.
* Un solo radio de esquina (``RADIUS``); los avatares son el único círculo.
* Las superficies se separan con líneas de 1 px, nunca con sombras.
"""

from __future__ import annotations

from functools import lru_cache
from tkinter import font as tkfont

import customtkinter as ctk

Color = tuple[str, str]

# Franja institucional (columna izquierda).
RAIL: Color = ("#0B2E5F", "#0C2547")
RAIL_HOVER: Color = ("#123B76", "#13315C")
RAIL_SELECTED: Color = ("#1A4A91", "#1A3F74")
RAIL_LINE: Color = ("#2A5596", "#234672")
RAIL_TEXT: Color = ("#F3F6FB", "#EAF0F8")
RAIL_TEXT_MUTED: Color = ("#AFC3E0", "#9DB1CE")

# Papel, superficies y líneas.
PAPER: Color = ("#F5F7FA", "#0E151F")
SURFACE: Color = ("#FCFDFE", "#141D2A")
SURFACE_TINT: Color = ("#EBF0F7", "#1A2535")
LINE: Color = ("#D3DBE6", "#273548")
LINE_STRONG: Color = ("#77879D", "#5D7290")  # Contorno de controles (contraste 3:1).

# Texto.
TEXT: Color = ("#16202E", "#E4EAF2")
TEXT_MUTED: Color = ("#55667D", "#94A4B9")

# Acento: azul UNEFA.
ACCENT: Color = ("#1554BE", "#2A6DDC")
ACCENT_HOVER: Color = ("#10449C", "#3D7DE8")
ACCENT_TEXT: Color = ("#1554BE", "#8DB8FF")  # Acento usado como texto sobre el papel.
ON_ACCENT: Color = ("#FBFCFE", "#FBFCFE")
DISABLED: Color = ("#B5C0CF", "#33435A")
AVATAR_GROUND = "#DCE8FB"  # Fondo del avatar, igual en ambos modos.
SKELETON: Color = ("#E1E7EF", "#1E2A3B")
SKELETON_PULSE: Color = ("#CDD6E2", "#2A394E")

# Estado de la IA (significado real, no decoración).
STATUS_OK = "#46C98B"
STATUS_OFF = "#E9B04A"

# Medidas en píxeles lógicos.
WINDOW_SIZE = (1080, 760)
WINDOW_MIN_SIZE = (900, 640)
RAIL_WIDTH = 236
RADIUS = 8
AVATAR_SIZE = 32
GUTTER = 28  # Margen lateral del expediente.
MEASURE_MAX = 700  # Ancho máximo de la columna de lectura.
MEASURE_MIN = 420

_PREFERRED_FAMILIES = ("Segoe UI", "SF Pro Text", "Helvetica Neue", "Noto Sans", "DejaVu Sans", "Arial")


@lru_cache(maxsize=1)
def _font_family() -> str:
    available = set(tkfont.families())
    return next((name for name in _PREFERRED_FAMILIES if name in available), "TkDefaultFont")


def font(size: int = 13, weight: str = "normal") -> ctk.CTkFont:
    """Fuente de la interfaz. Escala: 11, 12, 13, 15, 17 y 19. Requiere la ventana ya creada."""
    return ctk.CTkFont(family=_font_family(), size=size, weight=weight)


def hairline(master: object, color: Color = LINE, *, vertical: bool = False) -> ctk.CTkFrame:
    """Línea de 1 px.

    CustomTkinter redondea a par el alto del dibujo (1 px se vuelve 0), así que el color
    se aplica también al lienzo de fondo (``bg_color``), que sí ocupa el píxel.
    """
    size = {"width": 1} if vertical else {"height": 1}
    return ctk.CTkFrame(master, corner_radius=0, fg_color=color, bg_color=color, **size)


def dot(master: object, color: str | Color, size: int = 8) -> ctk.CTkFrame:
    """Punto de estado dibujado (no un carácter de texto)."""
    return ctk.CTkFrame(master, width=size, height=size, corner_radius=size // 2, fg_color=color)
