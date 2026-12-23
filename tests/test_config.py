from __future__ import annotations

from pathlib import Path

import pytest

from src.config import DEFAULT_GEMINI_MODEL, DEFAULT_TIMEOUT_SECONDS, PROJECT_ROOT, load_settings

ENV_VARS = ("GEMINI_API_KEY", "GEMINI_MODEL", "GEMINI_TIMEOUT_SECONDS", "INGECHAT_LOG_LEVEL")


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ENV_VARS:
        monkeypatch.delenv(name, raising=False)


def test_defaults_without_env_file(tmp_path: Path) -> None:
    settings = load_settings(tmp_path / "no-existe.env")
    assert settings.gemini_api_key is None
    assert settings.gemini_model == DEFAULT_GEMINI_MODEL
    assert settings.request_timeout_seconds == DEFAULT_TIMEOUT_SECONDS
    assert settings.data_dir == PROJECT_ROOT / "data"
    assert settings.images_dir == PROJECT_ROOT / "assets" / "images"


def test_reads_values_from_env_file(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "GEMINI_API_KEY= clave-de-prueba \nGEMINI_MODEL=otro-modelo\n"
        "GEMINI_TIMEOUT_SECONDS=12.5\nINGECHAT_LOG_LEVEL=debug\n",
        encoding="utf-8",
    )
    settings = load_settings(env_file)
    assert settings.gemini_api_key == "clave-de-prueba"
    assert settings.gemini_model == "otro-modelo"
    assert settings.request_timeout_seconds == 12.5
    assert settings.log_level == "DEBUG"


@pytest.mark.parametrize("raw", ["abc", "-3", "0"])
def test_invalid_timeout_falls_back_to_default(
    raw: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("GEMINI_TIMEOUT_SECONDS", raw)
    assert load_settings(tmp_path / "x.env").request_timeout_seconds == DEFAULT_TIMEOUT_SECONDS
