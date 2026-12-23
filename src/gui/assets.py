"""Carga y preparación de imágenes (logo, avatares e iconos)."""

from __future__ import annotations

import logging
from pathlib import Path

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageOps

from src.gui import theme

logger = logging.getLogger(__name__)

_SUPERSAMPLE = 4  # Se dibuja a mayor resolución y se reduce para suavizar bordes.
_PORTRAIT_HEAD_RATIO = 0.74
_AVATAR_BACKGROUND = "#DCE8FB"


class Assets:
    """Imágenes de la interfaz. Si un archivo falta, se usa un sustituto dibujado."""

    def __init__(self, images_dir: Path) -> None:
        self._images_dir = images_dir
        self.logo = self._load_logo("logo_unefa.png", height=52)
        self.bot_avatar = self._load_avatar("bot_avatar.png", fallback_letter="I", crop_top=True)
        self.user_avatar = self._load_avatar("user_avatar.jpg", fallback_letter="T")
        self.send_icon = _to_ctk(_draw_send_icon(72), 16)

    def window_icon(self) -> Image.Image | None:
        """Imagen cuadrada para el icono de la ventana, o ``None`` si no hay logo."""
        source = self._open("logo_unefa.png")
        if source is None:
            return None
        return ImageOps.pad(source.convert("RGBA"), (64, 64), color=(0, 0, 0, 0))

    def _open(self, filename: str) -> Image.Image | None:
        path = self._images_dir / filename
        try:
            with Image.open(path) as image:
                image.load()
                return image.copy()
        except (OSError, ValueError) as exc:
            logger.warning("No se pudo cargar la imagen %s: %s", path, exc)
            return None

    def _load_logo(self, filename: str, *, height: int) -> ctk.CTkImage | None:
        source = self._open(filename)
        if source is None:
            return None
        width = round(source.width * height / source.height)
        return ctk.CTkImage(light_image=source, dark_image=source, size=(width, height))

    def _load_avatar(self, filename: str, *, fallback_letter: str, crop_top: bool = False) -> ctk.CTkImage:
        source = self._open(filename)
        pixels = theme.AVATAR_SIZE * _SUPERSAMPLE
        if source is None:
            avatar = _draw_letter_avatar(fallback_letter, pixels)
        else:
            image = source.convert("RGBA")
            if crop_top:  # Retrato de cuerpo entero: se encuadra la cabeza.
                side = round(image.width * _PORTRAIT_HEAD_RATIO)
                left = (image.width - side) // 2
                image = image.crop((left, 0, left + side, min(side, image.height)))
            avatar = _circular(ImageOps.fit(image, (pixels, pixels)))
        return _to_ctk(avatar, theme.AVATAR_SIZE)


def _to_ctk(image: Image.Image, size: int) -> ctk.CTkImage:
    return ctk.CTkImage(light_image=image, dark_image=image, size=(size, size))


def _circular(image: Image.Image) -> Image.Image:
    """Recorta la imagen en círculo sobre un fondo claro, igual en ambos temas."""
    size = image.size
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size[0] - 1, size[1] - 1), fill=255)
    background = Image.new("RGBA", size, _AVATAR_BACKGROUND)
    background.alpha_composite(image)
    background.putalpha(mask)
    return background


def _draw_letter_avatar(letter: str, pixels: int) -> Image.Image:
    image = Image.new("RGBA", (pixels, pixels), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.ellipse((0, 0, pixels - 1, pixels - 1), fill=theme.ACCENT[0])
    draw.text((pixels / 2, pixels / 2), letter, fill=theme.ON_ACCENT[0], anchor="mm", font_size=pixels * 0.5)
    return image


def _draw_send_icon(pixels: int) -> Image.Image:
    """Avión de papel blanco, dibujado para no depender de un archivo externo."""
    image = Image.new("RGBA", (pixels, pixels), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    p = pixels
    body = [(0.08 * p, 0.12 * p), (0.94 * p, 0.50 * p), (0.08 * p, 0.88 * p), (0.26 * p, 0.50 * p)]
    draw.polygon(body, fill=theme.ON_ACCENT[0])
    draw.line([(0.26 * p, 0.50 * p), (0.60 * p, 0.50 * p)], fill=(0, 0, 0, 0), width=max(2, p // 14))
    return image
