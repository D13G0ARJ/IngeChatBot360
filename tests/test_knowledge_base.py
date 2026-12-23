from __future__ import annotations

import json
from pathlib import Path

from src.core.knowledge_base import KnowledgeBase
from src.core.local_responder import LocalResponder


def test_loads_project_data(knowledge: KnowledgeBase) -> None:
    assert list(knowledge.careers) == ["sistemas", "mecanica", "telecomunicaciones", "electrica"]
    assert len(knowledge.faqs) >= 8
    assert knowledge.institution.campus == "Miranda"
    assert "[cite" not in knowledge.institution.mission


def test_career_fields_are_parsed(knowledge: KnowledgeBase) -> None:
    sistemas = knowledge.careers["sistemas"]
    assert sistemas.name == "Ingeniería de Sistemas"
    assert sistemas.short_name == "Sistemas"
    assert knowledge.careers["telecomunicaciones"].short_name == "Telecomunicaciones"
    assert knowledge.careers["mecanica"].short_name == "Mecánica"

    first = sistemas.study_plan[0]
    assert first.label == "1° semestre"
    assert first.courses[0].name == "Educación Ambiental"
    assert first.courses[0].credits == 2
    assert knowledge.careers["electrica"].study_plan[1].label == "Semestres intermedios"


def test_every_career_has_the_essentials(knowledge: KnowledgeBase) -> None:
    for career in knowledge.careers.values():
        assert career.description, career.key
        assert career.graduate_profile, career.key
        assert career.career_paths, career.key
        assert career.duration, career.key
        assert career.study_plan, career.key


def test_prompt_context_mentions_all_careers(knowledge: KnowledgeBase) -> None:
    context = knowledge.to_prompt_context()
    for career in knowledge.careers.values():
        assert career.name in context
    assert "Preguntas frecuentes" in context


def test_only_sistemas_has_a_verified_study_plan(knowledge: KnowledgeBase) -> None:
    estimated = {key for key, career in knowledge.careers.items() if career.estimated}
    assert estimated == {"mecanica", "telecomunicaciones", "electrica"}


def test_faq_keywords_are_loaded(knowledge: KnowledgeBase) -> None:
    assert knowledge.faqs[0].keywords == ("requisitos", "recaudos", "documentos")


def test_files_saved_by_windows_editors_are_tolerated(tmp_path: Path) -> None:
    content = json.dumps({"nucleo": "Miranda"})
    (tmp_path / "unefa_info.json").write_text(content, encoding="utf-8-sig")  # Con marca BOM.
    (tmp_path / "faqs.json").write_bytes('{"preguntas_frecuentes": "ñ"}'.encode("cp1252"))  # No es UTF-8.

    knowledge = KnowledgeBase.load(tmp_path)

    assert knowledge.institution.place == "Núcleo Miranda"
    assert knowledge.faqs == ()


def test_wrongly_typed_values_are_discarded(tmp_path: Path) -> None:
    careers = tmp_path / "carreras"
    careers.mkdir()
    (careers / "ingenieria_civil.json").write_text(
        json.dumps(
            {
                "salidas_profesionales": "Analista",
                "plan_estudios": {"1": [{"asignatura": "Cálculo", "uc": True}]},
            }
        ),
        encoding="utf-8",
    )
    (tmp_path / "faqs.json").write_text(
        json.dumps({"preguntas_frecuentes": [{"pregunta": 123, "respuesta": "x"}]}), encoding="utf-8"
    )

    knowledge = KnowledgeBase.load(tmp_path)

    civil = knowledge.careers["civil"]
    assert civil.career_paths == ()
    assert civil.study_plan[0].courses[0].credits is None
    assert knowledge.faqs == ()
    LocalResponder(knowledge).respond("pensum de civil")  # No debe lanzar excepciones.


def test_missing_directory_yields_empty_knowledge(tmp_path: Path) -> None:
    knowledge = KnowledgeBase.load(tmp_path)
    assert knowledge.careers == {}
    assert knowledge.faqs == ()
    assert knowledge.institution.name == ""


def test_corrupt_and_partial_files_are_tolerated(tmp_path: Path) -> None:
    careers = tmp_path / "carreras"
    careers.mkdir()
    (careers / "ingenieria_rota.json").write_text("{ no es json", encoding="utf-8")
    (careers / "ingenieria_civil.json").write_text(
        json.dumps({"plan_estudios": {"1°_semestre": ["Cálculo", {"asignatura": "Física"}, 42]}}),
        encoding="utf-8",
    )
    (tmp_path / "faqs.json").write_text(
        json.dumps({"preguntas_frecuentes": [{"pregunta": "¿Sí?"}, "basura"]}), encoding="utf-8"
    )

    knowledge = KnowledgeBase.load(tmp_path)

    assert list(knowledge.careers) == ["civil"]
    civil = knowledge.careers["civil"]
    assert civil.name == "Ingeniería Civil"
    assert [course.name for course in civil.study_plan[0].courses] == ["Cálculo", "Física"]
    assert knowledge.faqs == ()
