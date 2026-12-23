"""Configuración de la aplicación, leída de variables de entorno (.env)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_GEMINI_MODEL = "gemini-flash-latest"
DEFAULT_TIMEOUT_SECONDS = 30.0


@dataclass(frozen=True)
class Settings:
    """Valores de configuración inmutables para toda la aplicación."""

    gemini_api_key: str | None
    gemini_model: str = DEFAULT_GEMINI_MODEL
    request_timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS
    log_level: str = "INFO"
    data_dir: Path = PROJECT_ROOT / "data"
    assets_dir: Path = PROJECT_ROOT / "assets"

    @property
    def images_dir(self) -> Path:
        return self.assets_dir / "images"


def _positive_float(raw: str | None, default: float) -> float:
    try:
        value = float(raw) if raw else default
    except ValueError:
        return default
    return value if value > 0 else default


def load_settings(env_file: Path | None = None) -> Settings:
    """Carga el archivo ``.env`` (si existe) y construye la configuración."""
    load_dotenv(env_file or PROJECT_ROOT / ".env")
    return Settings(
        gemini_api_key=(os.getenv("GEMINI_API_KEY") or "").strip() or None,
        gemini_model=(os.getenv("GEMINI_MODEL") or "").strip() or DEFAULT_GEMINI_MODEL,
        request_timeout_seconds=_positive_float(os.getenv("GEMINI_TIMEOUT_SECONDS"), DEFAULT_TIMEOUT_SECONDS),
        log_level=(os.getenv("INGECHAT_LOG_LEVEL") or "INFO").strip().upper(),
    )
