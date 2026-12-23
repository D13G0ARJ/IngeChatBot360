"""Lista los modelos de Gemini que tu clave puede usar para generar texto.

Uso (desde la raíz del proyecto):

    python -m scripts.list_models
"""

from __future__ import annotations

import sys

from google import genai
from google.genai import errors, types

from src.config import load_settings


def main() -> int:
    settings = load_settings()
    if not settings.gemini_api_key:
        print("GEMINI_API_KEY no está configurada. Copia .env.example como .env y agrega tu clave.")
        return 1

    client = genai.Client(
        api_key=settings.gemini_api_key,
        http_options=types.HttpOptions(timeout=int(settings.request_timeout_seconds * 1000)),
    )
    try:
        models = [
            model.name
            for model in client.models.list()
            if model.name and "generateContent" in (model.supported_actions or [])
        ]
    except errors.APIError as exc:
        print(f"La API rechazó la solicitud ({exc.code}): {exc.message}")
        return 1
    except Exception as exc:  # Sin conexión, tiempo de espera agotado, etc.
        print(f"No se pudo consultar la API: {exc}")
        return 1

    print(f"Modelo configurado: {settings.gemini_model}")
    print("Modelos disponibles para generar texto:")
    for name in sorted(models):
        print(f"  - {name.removeprefix('models/')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
