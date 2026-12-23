"""Configuración centralizada del registro (logging)."""

from __future__ import annotations

import logging

_LOG_FORMAT = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"
_NOISY_LOGGERS = ("httpx", "httpcore", "google_genai", "PIL")


def configure_logging(level: str = "INFO") -> None:
    """Configura el logger raíz una sola vez, al arrancar la aplicación."""
    numeric_level = getattr(logging, level.upper(), None)
    if not isinstance(numeric_level, int):
        numeric_level = logging.INFO
    logging.basicConfig(level=numeric_level, format=_LOG_FORMAT, datefmt="%H:%M:%S", force=True)
    for name in _NOISY_LOGGERS:
        logging.getLogger(name).setLevel(logging.WARNING)
