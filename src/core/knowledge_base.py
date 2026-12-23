"""Base de conocimiento local: carga y tipado de los archivos JSON de ``data/``."""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_CAREER_FILE_PREFIX = "ingenieria_"
_CAREER_NAME_PREFIX = re.compile(r"^ingenier[ií]a\s+(de|en)?\s*", re.IGNORECASE)


@dataclass(frozen=True)
class Course:
    name: str
    code: str | None = None
    credits: int | None = None


@dataclass(frozen=True)
class StudyPeriod:
    """Un semestre (o bloque de semestres) del plan de estudios."""

    label: str
    courses: tuple[Course, ...]


@dataclass(frozen=True)
class Career:
    key: str  # Identificador estable, p. ej. "sistemas".
    name: str  # Nombre completo, p. ej. "Ingeniería de Sistemas".
    description: str = ""
    graduate_profile: str = ""
    career_paths: tuple[str, ...] = ()
    duration: str = ""
    total_credits: str = ""
    regime: str = ""
    curriculum_year: str = ""
    study_plan: tuple[StudyPeriod, ...] = ()
    estimated: bool = False  # Resumen aproximado: sin pensum oficial con códigos.

    @property
    def short_name(self) -> str:
        """Nombre sin el prefijo «Ingeniería de/en», p. ej. "Sistemas"."""
        return _CAREER_NAME_PREFIX.sub("", self.name).strip() or self.name


@dataclass(frozen=True)
class Faq:
    question: str
    answer: str
    keywords: tuple[str, ...] = ()  # Palabras que por sí solas identifican la pregunta.


@dataclass(frozen=True)
class Institution:
    name: str = ""
    campus: str = ""
    site: str = ""
    mission: str = ""
    vision: str = ""
    location: str = ""
    address: str = ""
    chatbot_purpose: str = ""

    @property
    def place(self) -> str:
        """«Núcleo Miranda, Sede Los Teques», solo con las partes que existan."""
        parts = [f"Núcleo {self.campus}" if self.campus else "", f"Sede {self.site}" if self.site else ""]
        return ", ".join(part for part in parts if part)


@dataclass(frozen=True)
class KnowledgeBase:
    """Toda la información local disponible para responder sin IA."""

    careers: dict[str, Career] = field(default_factory=dict)
    faqs: tuple[Faq, ...] = ()
    institution: Institution = field(default_factory=Institution)

    @classmethod
    def load(cls, data_dir: Path) -> KnowledgeBase:
        """Lee ``data_dir``; los archivos ausentes o corruptos se omiten con un aviso."""
        careers: dict[str, Career] = {}
        for path in sorted((data_dir / "carreras").glob("*.json")):
            raw = _read_json(path)
            if isinstance(raw, dict):
                career = _parse_career(path.stem.removeprefix(_CAREER_FILE_PREFIX), raw)
                careers[career.key] = career

        faqs_raw = _read_json(data_dir / "faqs.json")
        faq_items = faqs_raw.get("preguntas_frecuentes", []) if isinstance(faqs_raw, dict) else []
        faqs = tuple(
            Faq(item["pregunta"], item["respuesta"], _strings(item.get("palabras_clave")))
            for item in (faq_items if isinstance(faq_items, list) else ())
            if isinstance(item, dict) and _text(item.get("pregunta")) and _text(item.get("respuesta"))
        )

        institution_raw = _read_json(data_dir / "unefa_info.json")
        if not isinstance(institution_raw, dict):
            institution_raw = {}
        institution = _parse_institution(institution_raw)
        careers = _sort_careers(careers, institution_raw.get("carreras_ingenieria_ofrecidas"))

        logger.info("Base de conocimiento cargada: %d carreras, %d FAQs.", len(careers), len(faqs))
        return cls(careers=careers, faqs=faqs, institution=institution)

    def to_prompt_context(self) -> str:
        """Resumen en texto plano para dar contexto verificado al modelo de IA."""
        lines: list[str] = []
        inst = self.institution
        if inst.name:
            lines.append(f"Institución: {inst.name}. {inst.place}.".replace(". .", "."))
        if inst.location:
            lines.append(f"Ubicación: {inst.location}")
        for career in self.careers.values():
            lines.append(f"\n## {career.name}")
            for label, value in (
                ("Descripción", career.description),
                ("Perfil del egresado", career.graduate_profile),
                ("Duración", career.duration),
                ("Unidades de crédito", career.total_credits),
                ("Régimen", career.regime),
                ("Salidas profesionales", "; ".join(career.career_paths)),
            ):
                if value:
                    lines.append(f"{label}: {value}")
            for period in career.study_plan:
                courses = ", ".join(course.name for course in period.courses)
                lines.append(f"{period.label}: {courses}")
        if self.faqs:
            lines.append("\n## Preguntas frecuentes")
            lines.extend(f"P: {faq.question}\nR: {faq.answer}" for faq in self.faqs)
        return "\n".join(lines).strip()


def _read_json(path: Path) -> Any:
    if not path.is_file():
        logger.warning("Archivo de datos no encontrado: %s", path)
        return None
    try:
        # "utf-8-sig" tolera la marca BOM que añaden algunos editores de Windows.
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:  # ValueError cubre JSON inválido y codificación errónea.
        logger.error("No se pudo leer %s: %s", path, exc)
        return None


def _parse_career(key: str, raw: dict[str, Any]) -> Career:
    plan = raw.get("plan_estudios")
    parsed = (
        StudyPeriod(label=_period_label(label), courses=_parse_courses(courses))
        for label, courses in (plan.items() if isinstance(plan, dict) else ())
    )
    periods = tuple(period for period in parsed if period.courses)
    total_credits = str(raw.get("unidades_credito_totales") or "")
    return Career(
        key=key.lower(),
        name=str(raw.get("nombre") or f"Ingeniería {key.capitalize()}"),
        description=str(raw.get("descripcion") or ""),
        graduate_profile=str(raw.get("perfil_egresado") or ""),
        career_paths=_strings(raw.get("salidas_profesionales")),
        duration=str(raw.get("duracion") or ""),
        total_credits=total_credits,
        regime=str(raw.get("regimen") or ""),
        curriculum_year=str(raw.get("vigencia_pensum") or ""),
        study_plan=periods,
        estimated="estimad" in total_credits.lower()
        or not any(course.code for period in periods for course in period.courses),
    )


def _text(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def _strings(value: Any) -> tuple[str, ...]:
    """Lista de textos no vacíos; cualquier otra cosa se descarta."""
    if not isinstance(value, list):
        return ()
    return tuple(item.strip() for item in value if isinstance(item, str) and item.strip())


def _sort_careers(careers: dict[str, Career], official_order: Any) -> dict[str, Career]:
    """Ordena las carreras como las lista la institución; el resto va al final."""
    order = [str(name) for name in official_order] if isinstance(official_order, list) else []

    def position(career: Career) -> int:
        return order.index(career.name) if career.name in order else len(order)

    return {career.key: career for career in sorted(careers.values(), key=position)}


def _period_label(raw_label: str) -> str:
    """Convierte "1°_semestre" en "1° semestre" y "semestres_intermedios" en "Semestres intermedios"."""
    label = raw_label.replace("_", " ").strip()
    return label[:1].upper() + label[1:]


def _parse_courses(raw: Any) -> tuple[Course, ...]:
    if isinstance(raw, str):
        return (Course(name=raw),)
    if not isinstance(raw, list):
        return ()
    courses: list[Course] = []
    for item in raw:
        if isinstance(item, str):
            courses.append(Course(name=item))
        elif isinstance(item, dict) and item.get("asignatura"):
            credits = item.get("uc")
            courses.append(
                Course(
                    name=str(item["asignatura"]),
                    code=item.get("codigo"),
                    credits=credits if isinstance(credits, int) and not isinstance(credits, bool) else None,
                )
            )
    return tuple(courses)


def _parse_institution(raw: dict[str, Any]) -> Institution:
    contact = raw.get("contacto")
    about = raw.get("acerca_del_chatbot")
    return Institution(
        name=str(raw.get("nombre_institucion") or ""),
        campus=str(raw.get("nucleo") or ""),
        site=str(raw.get("sede") or ""),
        mission=str(raw.get("mision") or ""),
        vision=str(raw.get("vision") or ""),
        location=str(raw.get("ubicacion") or ""),
        address=str(contact.get("direccion_fisica") or "") if isinstance(contact, dict) else "",
        chatbot_purpose=str(about.get("proposito") or "") if isinstance(about, dict) else "",
    )
