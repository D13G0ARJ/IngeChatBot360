from __future__ import annotations

import pytest

from src.core.knowledge_base import KnowledgeBase
from src.core.local_responder import LocalResponder
from src.core.models import RecordRow, Suggestion


@pytest.fixture(scope="module")
def responder(knowledge: KnowledgeBase) -> LocalResponder:
    return LocalResponder(knowledge)


@pytest.mark.parametrize(
    ("message", "career_key"),
    [
        ("Ingeniería de Sistemas", "sistemas"),
        ("ingenieria mecanica", "mecanica"),
        ("Ingeniería Mecánica", "mecanica"),
        ("INGENIERÍA ELÉCTRICA", "electrica"),
        ("Ingeniería en Telecomunicaciones", "telecomunicaciones"),
        ("telecom", "telecomunicaciones"),
        ("¿y los requisitos?", None),
    ],
)
def test_detect_career(responder: LocalResponder, message: str, career_key: str | None) -> None:
    career = responder.detect_career(message)
    assert (career.key if career else None) == career_key


@pytest.mark.parametrize(
    ("message", "expected_fragment"),
    [
        ("Pensum de Sistemas", "Plan de estudios de Ingeniería de Sistemas"),
        ("hola, pensum de sistemas", "Plan de estudios de Ingeniería de Sistemas"),
        ("Háblame del plan de estudios de Ingeniería de Sistemas.", "Plan de estudios de Ingeniería de Sis"),
        ("¿Qué materias ve Mecánica?", "Plan de estudios de Ingeniería Mecánica"),
        ("Perfil del egresado de Eléctrica", "ingeniero eléctrico egresado"),
        ("Salidas profesionales de Telecomunicaciones", "Salidas profesionales de Ingeniería en Tele"),
        ("¿En qué puede trabajar un ingeniero mecánico?", "Salidas profesionales de Ingeniería Mecánica"),
        ("¿Cuánto dura Ingeniería Eléctrica?", "duración de 10 semestres"),
        ("¿Cuántos semestres dura Ingeniería de Sistemas?", "duración de 10 semestres"),
        ("¿Qué es Ingeniería de Sistemas?", "forma profesionales capacitados"),
        ("¿Qué se estudia en Ingeniería Mecánica?", "sistemas mecánicos, térmicos y fluidos"),
    ],
)
def test_career_topics(responder: LocalResponder, message: str, expected_fragment: str) -> None:
    reply = responder.respond(message)
    assert reply is not None
    assert expected_fragment in reply.plain_text()
    assert reply.career_key is not None


def test_study_plan_is_a_table_per_semester(responder: LocalResponder) -> None:
    reply = responder.respond("pensum de sistemas")
    assert reply is not None
    assert reply.title == "Plan de estudios de Ingeniería de Sistemas"
    assert reply.column_headers == ("Código", "Asignatura", "UC")
    assert not reply.estimated

    first = reply.sections[0]
    assert (first.title, first.summary) == ("1° semestre", "22 UC")
    assert first.rows[0] == RecordRow("Educación Ambiental", code="ADG-25132", value="2")
    assert "_semestre" not in reply.plain_text()


def test_study_plan_admits_when_the_data_does_not_add_up(responder: LocalResponder) -> None:
    """El pensum cargado suma 216 UC y la carrera declara 224: se informa, no se oculta."""
    reply = responder.respond("pensum de sistemas")
    assert reply is not None
    total = reply.sections[-1]
    assert (total.title, total.summary, total.rows) == ("Total listado", "216 UC", ())
    assert "lista 9 períodos y 216 UC; el total declarado es 224 UC" in reply.footnote


def test_estimated_careers_are_labelled(responder: LocalResponder) -> None:
    plan = responder.respond("pensum de mecánica")
    assert plan is not None
    assert plan.estimated
    assert plan.column_headers == ()
    assert all(section.summary == "" for section in plan.sections)
    assert plan.sections[1].title == "Semestres intermedios"
    assert "no el pensum oficial" in plan.footnote

    overview = responder.respond("Ingeniería Eléctrica")
    assert overview is not None
    assert overview.estimated


def test_topic_reply_suggests_the_other_topics(responder: LocalResponder) -> None:
    reply = responder.respond("Pensum de Sistemas")
    assert reply is not None
    assert reply.suggestions == (
        Suggestion("Perfil del egresado", "Perfil del egresado de Sistemas"),
        Suggestion("Salidas profesionales", "Salidas profesionales de Sistemas"),
        Suggestion("Duración", "Duración de Sistemas"),
    )


def test_every_suggestion_gets_a_local_answer(responder: LocalResponder, knowledge: KnowledgeBase) -> None:
    """Ningún botón de siguiente paso debe depender de la IA."""
    pending = list(responder.default_suggestions())
    seen: set[str] = set()
    while pending:
        suggestion = pending.pop()
        if suggestion.message in seen:
            continue
        seen.add(suggestion.message)
        reply = responder.respond(suggestion.message)
        assert reply is not None, suggestion
        pending.extend(reply.suggestions)
    assert len(seen) >= 1 + len(knowledge.careers) * 5


def test_career_name_alone_gives_overview(responder: LocalResponder) -> None:
    reply = responder.respond("Ingeniería Mecánica")
    assert reply is not None
    assert reply.title == "Ingeniería Mecánica"
    assert reply.text.startswith("La Ingeniería Mecánica de la UNEFA")
    assert reply.sections[0].rows[0] == RecordRow("Duración", value="10 semestres (5 años)")
    # La ficha ya muestra la duración, así que no se ofrece como siguiente paso.
    assert [s.label for s in reply.suggestions] == ["Pensum", "Perfil del egresado", "Salidas profesionales"]


@pytest.mark.parametrize(
    ("message", "expected_fragment"),
    [
        ("¿y cuánto dura?", "Ingeniería Mecánica tiene una duración"),
        ("¿y de qué trata?", "sistemas mecánicos"),
        ("¿y el perfil del egresado?", "egresado en Ingeniería Mecánica"),
    ],
)
def test_follow_up_uses_the_conversation_career(
    responder: LocalResponder, message: str, expected_fragment: str
) -> None:
    reply = responder.respond(message, context_career="mecanica")
    assert reply is not None
    assert reply.career_key == "mecanica"
    assert expected_fragment in reply.plain_text()


def test_topic_without_career_asks_which_one(responder: LocalResponder) -> None:
    reply = responder.respond("pensum")
    assert reply is not None
    assert reply.text == "¿De cuál carrera te gustaría conocer el pensum?"
    assert Suggestion("Sistemas", "Pensum de Sistemas") in reply.suggestions


@pytest.mark.parametrize(
    ("message", "expected_fragment"),
    [
        ("Requisitos de inscripción", "título de bachiller"),
        ("requisitos", "título de bachiller"),
        ("¿Cuáles son los requisitos para inscribirme en sistemas?", "título de bachiller"),
        ("¿Hay becas?", "becas o ayudas estudiantiles"),
        ("¿Hay becas para sistemas?", "becas o ayudas estudiantiles"),
        ("Becas y ayudas", "becas o ayudas estudiantiles"),
        ("ayuda económica", "becas o ayudas estudiantiles"),
        ("horario de atención", "horario de atención"),
        ("¿Cómo entro a la biblioteca virtual?", "biblioteca virtual"),
        ("¿Cómo puedo obtener una copia de mi pensum?", "copia oficial de tu pensum"),
        ("Cursos de nivelación", "cursos de nivelación"),
        ("¿Qué es un propedéutico?", "programas propedéuticos"),
    ],
)
def test_faqs(responder: LocalResponder, message: str, expected_fragment: str) -> None:
    reply = responder.respond(message)
    assert reply is not None
    assert expected_fragment in reply.text


@pytest.mark.parametrize(
    "message",
    [
        # Vacíos o sin contenido.
        "a",
        "de",
        "?",
        "",
        "   ",
        # Preguntas abiertas: la carrera o el tema aparecen, pero se pregunta otra cosa.
        "¿cuánto cuesta la matrícula?",
        "¿Por qué sistemas tiene tantas matemáticas al inicio de la carrera?",
        "¿Qué diferencia hay entre sistemas y telecomunicaciones?",
        "¿Qué es el servicio comunitario en sistemas?",
        "¿puedo trabajar mientras estudio mecánica?",
        "¿Cuál es el perfil de ingreso de sistemas?",
        "¿Cuánto cuesta estudiar sistemas?",
        "sistemas es difícil?",
        "odio mecánica",
        # Nombres de asignaturas que contienen el nombre de una carrera.
        "mecánica de fluidos",
        "sistemas eléctricos de potencia",
        # Frases de tema dentro de otras preguntas.
        "¿Qué es una unidad de crédito?",
        "creo que estoy perdido",
        "¿Cuánto tiempo tengo para inscribirme?",
        "¿Cuántas materias puedo inscribir por semestre?",
        "¿Qué materiales necesito para dibujo técnico?",
        "salidas de emergencia",
        "quiero trabajar y estudiar a la vez",
        # Una sola palabra parecida a la de una pregunta frecuente.
        "estudio",
        "¿Cuándo son las inscripciones?",
        "necesito ayuda con mi inscripción",
        # Cortesías seguidas de una pregunta real.
        "hola, ¿cuánto cuesta la inscripción?",
        "buenas, tienen ingeniería civil?",
        "menu del comedor",
        "opciones de pago",
        "gracias pero no era eso",
        "no gracias",
        # Palabras institucionales en otro contexto.
        "materias de visión artificial",
        "misión imposible",
        "la misión de la carrera de sistemas",
        "¿Dónde están los baños?",
        "correo del coordinador de sistemas",
        "contactar al coordinador",
    ],
)
def test_anything_not_fully_understood_is_left_to_the_ai(responder: LocalResponder, message: str) -> None:
    assert responder.respond(message) is None


@pytest.mark.parametrize(
    "message", ["¿Cuánto tiempo tengo para inscribirme?", "¿Cuántas materias puedo inscribir?"]
)
def test_context_career_does_not_hijack_other_questions(responder: LocalResponder, message: str) -> None:
    assert responder.respond(message, context_career="mecanica") is None


@pytest.mark.parametrize(
    ("message", "expected_fragment"),
    [
        ("¿Cuál es la misión?", "modernizar y optimizar"),
        ("visión de la UNEFA", "a la vanguardia"),
        ("contacto", "Los Teques, Miranda"),
        ("¿Dónde queda la sede?", "Los Teques, Miranda"),
        ("¿Qué significa UNEFA?", "Universidad Nacional Experimental"),
        ("que es unefa", "Universidad Nacional Experimental"),
    ],
)
def test_institutional_information(responder: LocalResponder, message: str, expected_fragment: str) -> None:
    reply = responder.respond(message)
    assert reply is not None
    assert expected_fragment in reply.text


@pytest.mark.parametrize(
    ("message", "expected_fragment"),
    [
        ("hola", "¡Hola!"),
        ("Buenos días", "¡Hola!"),
        ("muchas gracias", "Con gusto"),
        ("¿Quién eres?", "IngeChat 360°"),
        ("ayuda", "Puedo contarte"),
        ("¿Qué carreras hay?", "Ingeniería de Sistemas  Pensum completo"),
        ("¿Qué carreras ofrece la UNEFA?", "Ingeniería Mecánica  Resumen estimado"),
        ("carreras disponibles", "Oferta académica"),
    ],
)
def test_small_talk_and_navigation(responder: LocalResponder, message: str, expected_fragment: str) -> None:
    reply = responder.respond(message)
    assert reply is not None
    assert expected_fragment in reply.plain_text()


def test_empty_knowledge_base_never_fails() -> None:
    responder = LocalResponder(KnowledgeBase())
    for message in ("pensum de sistemas", "pensum", "requisitos de inscripción", "¿Qué carreras hay?"):
        responder.respond(message)  # No debe lanzar excepciones.
    assert responder.respond("requisitos de inscripción") is None
    assert responder.respond("pensum") is None  # Sin carreras no hay a cuál referirse.
    assert responder.default_suggestions() == ()
