from __future__ import annotations

import pytest

from src.core.text import contains_phrase, find_phrase, keywords, normalize, strip_markdown


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("¿Ingeniería Mecánica?", "ingenieria mecanica"),
        ("  DURACIÓN   de  Eléctrica!! ", "duracion de electrica"),
        ("1° semestre", "1 semestre"),
        ("¡¿...?!", ""),
    ],
)
def test_normalize(raw: str, expected: str) -> None:
    assert normalize(raw) == expected


def test_keywords_drop_stopwords_and_reduce_plurals() -> None:
    assert keywords("¿Cuáles son los requisitos de inscripción?") == ["requis", "inscri"]
    assert keywords("becas") == keywords("beca")


def test_keywords_ignore_custom_words() -> None:
    assert keywords("carreras de ingeniería", frozenset({"carreras", "ingenieria"})) == []


def test_contains_phrase_matches_only_at_word_start() -> None:
    assert contains_phrase("plan de estudios", "plan de estudio")
    assert not contains_phrase("television", "vision")
    assert contains_phrase("cual es la vision", "vision", whole=True)
    assert not contains_phrase("visionario", "vision", whole=True)
    assert find_phrase("hola mundo", "hola") == 0
    assert find_phrase("hola mundo", "mundo") == 5
    assert find_phrase("hola mundo", "undo") == -1


def test_strip_markdown() -> None:
    markdown = "## Título\n\n**Negrita** y *cursiva* con `código`.\n\n* uno\n- dos\n\n\n\n[UNEFA](https://unefa.edu.ve)"
    assert strip_markdown(markdown) == (
        "Título\n\nNegrita y cursiva con código.\n\n• uno\n• dos\n\nUNEFA (https://unefa.edu.ve)"
    )


def test_strip_markdown_keeps_plain_text_and_math() -> None:
    assert strip_markdown("El área es 2 * 3 * 4.") == "El área es 2 * 3 * 4."
