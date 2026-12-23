"""Utilidades de texto: normalización, tokenización y limpieza de Markdown."""

from __future__ import annotations

import re
import unicodedata

_NON_ALPHANUMERIC = re.compile(r"[^a-z0-9]+")
_STEM_LENGTH = 6

STOPWORDS = frozenset(
    "a al algo como con cual cuales cuando de del donde el en es esta estan este esto hay la las "
    "le lo los mas me mi mis muy no o para por puedo puede puedes que quiero saber se ser si sobre "
    "son su sus te tiene tienen tu un una uno y ya dime hablame cuentame favor "
    "cuanto cuanta cuantos cuantas".split()
)


def normalize(text: str) -> str:
    """Devuelve el texto en minúsculas, sin acentos ni puntuación."""
    decomposed = unicodedata.normalize("NFKD", text.lower())
    without_accents = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return _NON_ALPHANUMERIC.sub(" ", without_accents).strip()


def stem(token: str) -> str:
    """Raíz aproximada de una palabra (plural y sufijos), suficiente para comparar."""
    if len(token) > 3 and token.endswith("s"):
        token = token[:-1]
    return token[:_STEM_LENGTH]


def keywords(text: str, ignore: frozenset[str] = frozenset()) -> list[str]:
    """Raíces de las palabras significativas de un texto, sin duplicados."""
    seen: dict[str, None] = {}
    for token in normalize(text).split():
        if token in STOPWORDS or token in ignore or len(token) < 2:
            continue
        seen.setdefault(stem(token))
    return list(seen)


def contains_phrase(normalized_text: str, phrase: str, *, whole: bool = False) -> bool:
    """Indica si ``phrase`` aparece al inicio de una palabra de ``normalized_text``.

    Con ``whole=True`` exige además que la frase termine en un límite de palabra.
    """
    return find_phrase(normalized_text, phrase, whole=whole) >= 0


def find_phrase(normalized_text: str, phrase: str, *, whole: bool = False) -> int:
    """Posición de ``phrase`` (alineada a inicio de palabra) o ``-1`` si no aparece."""
    needle = f" {phrase} " if whole else f" {phrase}"
    return f" {normalized_text} ".find(needle)


def remove_phrase(normalized_text: str, phrase: str, *, whole: bool = False) -> str | None:
    """Quita ``phrase`` (hasta el final de su última palabra) o devuelve ``None`` si no aparece."""
    start = find_phrase(normalized_text, phrase, whole=whole)
    if start < 0:
        return None
    end = normalized_text.find(" ", start + len(phrase))
    tail = normalized_text[end:] if end >= 0 else ""
    return " ".join((normalized_text[:start] + tail).split())


_MARKDOWN_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"^\s*```.*$\n?", re.MULTILINE), ""),  # Cercas de código.
    (re.compile(r"^\s{0,3}#{1,6}\s+", re.MULTILINE), ""),  # Encabezados.
    (re.compile(r"^(\s*)[*\-+]\s+", re.MULTILINE), r"\1• "),  # Viñetas.
    (re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)"), r"\1 (\2)"),  # Enlaces.
    (re.compile(r"\*\*(.+?)\*\*", re.DOTALL), r"\1"),  # Negrita.
    (re.compile(r"__(.+?)__", re.DOTALL), r"\1"),
    (re.compile(r"(?<![\w*])\*(?!\s)([^*\n]+?)(?<!\s)\*(?![\w*])"), r"\1"),  # Cursiva.
    (re.compile(r"`([^`\n]*)`"), r"\1"),  # Código en línea.
    (re.compile(r"\n{3,}"), "\n\n"),
)


def strip_markdown(text: str) -> str:
    """Convierte Markdown sencillo en texto plano legible en una etiqueta."""
    for pattern, replacement in _MARKDOWN_RULES:
        text = pattern.sub(replacement, text)
    return text.strip()
