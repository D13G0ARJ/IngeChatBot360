"""Respuestas basadas en reglas a partir de la base de conocimiento local.

El respondedor no guarda estado: recibe el mensaje y, opcionalmente, la carrera
de la que se venía hablando, y devuelve una respuesta o ``None`` si no sabe.

Es deliberadamente conservador. Solo responde cuando el mensaje se entiende por
completo (carrera, tema y poco más); si sobran palabras con significado, prefiere
devolver ``None`` y dejar la pregunta a la IA antes que dar una respuesta equivocada.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from enum import Enum

from src.core.knowledge_base import Career, Faq, KnowledgeBase
from src.core.models import BotReply, RecordRow, RecordSection, Suggestion
from src.core.text import STOPWORDS, find_phrase, keywords, normalize, remove_phrase, stem


class Topic(Enum):
    STUDY_PLAN = "Pensum"
    PROFILE = "Perfil del egresado"
    CAREER_PATHS = "Salidas profesionales"
    DURATION = "Duración"
    DESCRIPTION = "Descripción"


# Frases normalizadas que delatan cada tema. El orden de los temas define la prioridad.
# Todas exigen palabra completa salvo las que terminan en «*», que admiten sufijos.
_TOPIC_PHRASES: dict[Topic, tuple[str, ...]] = {
    Topic.STUDY_PLAN: ("pensum", "plan de estudio*", "materias", "asignaturas", "malla curricular", "malla"),
    Topic.PROFILE: ("perfil", "egresad*"),
    Topic.CAREER_PATHS: (
        "salidas profesionales",
        "salida profesional",
        "salidas laborales",
        "salidas",
        "campo laboral",
        "mercado laboral",
        "campo de trabajo",
        "puedo trabajar",
        "puede trabajar",
    ),
    Topic.DURATION: (
        "duracion",
        "cuantos semestres",
        "cuantos anos",
        "cuanto tiempo dura",
        "cuanto dura",
        "dura",
    ),
    Topic.DESCRIPTION: ("descripcion", "que es", "de que trata", "en que consiste", "que se estudia"),
}

# Raíces con las que se reconoce cada carrera; las no listadas usan su propia clave.
_CAREER_ALIASES: dict[str, tuple[str, ...]] = {
    "sistemas": ("sistemas", "informatica", "computacion"),
    "mecanica": ("mecanic",),
    "telecomunicaciones": ("telecom",),
    "electrica": ("electric",),
}

# Temas que se ofrecen como siguiente paso tras hablar de una carrera.
_SUGGESTED_TOPICS = (Topic.STUDY_PLAN, Topic.PROFILE, Topic.CAREER_PATHS, Topic.DURATION)

# Palabras del dominio que no cambian el sentido de una pregunta ya entendida.
_NEUTRAL_WORDS = frozenset(
    "ingenieria ingeniero ingeniera ingenieros carrera carreras unefa universidad profesional "
    "profesionales laboral laborales completo completa oficial ve ven veo lleva llevan dame dar "
    "muestrame mostrar ver conocer informacion info gustaria podrias necesito quisiera total "
    "hola buenas buenos dias tardes noches".split()
)
_CAREER_LIST_WORDS = frozenset(
    "ofrece ofrecen existen disponibles imparten dictan estudiar otra otras ingenierias".split()
)
_INSTITUTION_WORDS = frozenset("institucion institucional sede nucleo miranda teques significa".split())
_COURTESY_WORDS = frozenset("muchas mucho amable bien todo ok vale listo".split())

# Palabras tan comunes en el dominio que no ayudan a distinguir una FAQ de otra.
_FAQ_IGNORED_WORDS = frozenset(
    {"unefa", "ingenieria", "carrera", "carreras", "universidad", "nucleo", "miranda", "sede", "teques"}
)
_FAQ_MIN_SCORE = 0.6
_FAQ_MIN_MATCHES = 2
_FAQ_KEYWORD_MAX_QUERY = 4  # Una palabra clave basta solo en preguntas cortas.

_CAREER_LIST_PHRASES = ("carreras", "ingenierias", "otra carrera")
_MISSION_PHRASES = ("mision",)
_VISION_PHRASES = ("vision",)
_NAME_PHRASES = (
    "nombre de la institucion",
    "nombre de la universidad",
    "que significa unefa",
    "significa unefa",
    "que es la unefa",
    "que es unefa",
)
_CONTACT_PHRASES = (
    "contacto",
    "telefono",
    "telefonos",
    "correo",
    "direccion",
    "ubicacion",
    "donde queda",
    "donde esta",
    "donde se ubica",
)
_GREETINGS = ("hola", "buenas", "buenos dias", "buen dia", "saludos", "que tal")
_THANKS = ("gracias", "muy amable")
_FAREWELLS = ("adios", "chao", "hasta luego", "nos vemos")
_HELP = ("ayuda", "que puedes hacer", "opciones", "menu")
_ABOUT = ("quien eres", "que eres", "como te llamas", "ingechat 360", "ingechat")

REQUIREMENTS_SUGGESTION = "Requisitos de inscripción"
_FIRST_NUMBER = re.compile(r"\d+")


class LocalResponder:
    """Resuelve preguntas con datos locales, sin depender de servicios externos."""

    def __init__(self, knowledge: KnowledgeBase) -> None:
        self._knowledge = knowledge
        self._faq_keywords = [frozenset(keywords(faq.question, _FAQ_IGNORED_WORDS)) for faq in knowledge.faqs]
        self._faq_triggers = [
            frozenset(stem(normalize(word)) for word in faq.keywords) for faq in knowledge.faqs
        ]
        frequency = Counter(word for words in self._faq_keywords for word in words)
        total = len(knowledge.faqs)
        self._faq_idf = {word: math.log((total + 1) / count) for word, count in frequency.items()}
        self._rare_word_idf = math.log(total + 1) if total else 1.0

    # ------------------------------------------------------------------ API

    def respond(self, message: str, context_career: str | None = None) -> BotReply | None:
        """Devuelve una respuesta local o ``None`` si conviene consultar a la IA."""
        text = normalize(message)
        if not text:
            return None

        career, without_career = self._extract_career(text)
        topic, remainder = _extract_topic(without_career)
        understood = not _leftover(remainder)

        if career and topic and understood:
            return self._topic_reply(career, topic)

        faq = self._match_faq(without_career)
        if faq:
            return BotReply(faq.answer, self._career_name_suggestions(), title=faq.question)

        if career:
            # Solo el nombre de la carrera: ficha general. Cualquier otra cosa es para la IA.
            return self.career_overview(career) if understood and not topic else None

        institutional = self._institutional_reply(text)
        if institutional:
            return institutional

        if topic:
            if not understood:
                return None
            remembered = self._knowledge.careers.get(context_career or "")
            if remembered:
                return self._topic_reply(remembered, topic)
            # «¿Qué es…?» sin carrera no pregunta por una carrera.
            return None if topic is Topic.DESCRIPTION else self._ask_which_career(topic)

        if _only(text, _CAREER_LIST_PHRASES, _CAREER_LIST_WORDS):
            return self.career_list()
        return self._small_talk(text)

    def detect_career(self, message: str) -> Career | None:
        """Carrera mencionada en el mensaje (la primera, si hay varias)."""
        return self._extract_career(normalize(message))[0]

    def career_overview(self, career: Career) -> BotReply:
        facts = [
            RecordRow(label, value=value)
            for label, value in (
                ("Duración", career.duration),
                ("Unidades de crédito", career.total_credits),
                ("Régimen", career.regime),
                ("Pensum vigente", career.curriculum_year),
            )
            if value
        ]
        return BotReply(
            career.description or "Aún no tengo la descripción de esta carrera.",
            # La ficha ya muestra la duración: no se ofrece como siguiente paso.
            _topic_suggestions(career, exclude=Topic.DURATION),
            career_key=career.key,
            title=career.name,
            sections=(RecordSection("Ficha de la carrera", tuple(facts)),) if facts else (),
            estimated=career.estimated,
        )

    def career_list(self) -> BotReply:
        careers = self._knowledge.careers.values()
        if not careers:
            return BotReply("Por ahora no tengo carreras registradas en mi base de datos.")
        rows = tuple(
            RecordRow(career.name, value="Resumen estimado" if career.estimated else "Pensum completo")
            for career in careers
        )
        return BotReply(
            "Puedo orientarte sobre estas carreras. ¿Cuál te interesa?",
            self._career_name_suggestions(),
            title="Carreras de Ingeniería de la sede",
            sections=(RecordSection("Oferta académica", rows),),
        )

    def default_suggestions(self) -> tuple[Suggestion, ...]:
        """Sugerencias generales: una por carrera más los requisitos de inscripción."""
        return self._career_name_suggestions()

    # ------------------------------------------------------------ Carreras

    def _extract_career(self, text: str) -> tuple[Career | None, str]:
        """Primera carrera mencionada y el texto sin la palabra que la nombra."""
        best: tuple[int, Career, str] | None = None
        for key, career in self._knowledge.careers.items():
            for alias in _CAREER_ALIASES.get(key, (key,)):
                position = find_phrase(text, alias)
                if position >= 0 and (best is None or position < best[0]):
                    best = (position, career, alias)
        if best is None:
            return None, text
        return best[1], remove_phrase(text, best[2]) or ""

    def _topic_reply(self, career: Career, topic: Topic) -> BotReply:
        reply = _TOPIC_BUILDERS[topic](career)
        return BotReply(
            reply.text,
            _topic_suggestions(career, exclude=topic),
            career_key=career.key,
            title=reply.title or f"{topic.value} de {career.name}",
            sections=reply.sections,
            footnote=reply.footnote,
            column_headers=reply.column_headers,
            estimated=career.estimated,
        )

    def _ask_which_career(self, topic: Topic) -> BotReply | None:
        careers = self._knowledge.careers.values()
        if not careers:
            return None
        suggestions = tuple(
            Suggestion(career.short_name, f"{topic.value} de {career.short_name}") for career in careers
        )
        return BotReply(
            f"¿De cuál carrera te gustaría conocer {_article(topic)} {topic.value.lower()}?", suggestions
        )

    def _career_name_suggestions(self) -> tuple[Suggestion, ...]:
        names = [career.name for career in self._knowledge.careers.values()]
        if self._knowledge.faqs:
            names.append(REQUIREMENTS_SUGGESTION)
        return tuple(Suggestion(name) for name in names)

    # ---------------------------------------------------------------- FAQs

    def _match_faq(self, text: str) -> Faq | None:
        """FAQ que mejor responde al texto: por palabra clave o por varias coincidencias."""
        query = keywords(text, _FAQ_IGNORED_WORDS)
        if not query:
            return None
        query_weight = sum(self._faq_idf.get(word, self._rare_word_idf) for word in query)
        best_score, best_faq = 0.0, None
        for faq, faq_words, triggers in zip(
            self._knowledge.faqs, self._faq_keywords, self._faq_triggers, strict=True
        ):
            matched = [word for word in query if word in faq_words]
            score = sum(self._faq_idf[word] for word in matched) / query_weight
            by_keyword = len(query) <= _FAQ_KEYWORD_MAX_QUERY and any(word in triggers for word in query)
            by_overlap = len(matched) >= _FAQ_MIN_MATCHES and score >= _FAQ_MIN_SCORE
            if by_keyword:
                score += 1.0  # Una palabra clave pesa más que cualquier coincidencia parcial.
            if (by_keyword or by_overlap) and score > best_score:
                best_score, best_faq = score, faq
        return best_faq

    # ------------------------------------------------- Institución y cortesía

    def _institutional_reply(self, text: str) -> BotReply | None:
        inst = self._knowledge.institution
        answer = title = ""
        if _only(text, _MISSION_PHRASES, _INSTITUTION_WORDS):
            answer, title = inst.mission, "Misión"
        elif _only(text, _VISION_PHRASES, _INSTITUTION_WORDS):
            answer, title = inst.vision, "Visión"
        elif _only(text, _NAME_PHRASES, _INSTITUTION_WORDS):
            answer = "\n".join(part for part in (inst.name, inst.place) if part)
        elif _only(text, _CONTACT_PHRASES, _INSTITUTION_WORDS):
            details = [value for value in (inst.location, inst.address) if value]
            if details:
                title = "Ubicación"
                answer = (
                    "\n".join(details)
                    + "\n\nPara teléfonos y correos actualizados, consulta los canales oficiales de la UNEFA."
                )
        return BotReply(answer, self._career_name_suggestions(), title=title) if answer else None

    def _small_talk(self, text: str) -> BotReply | None:
        """Saludos y cortesías, solo cuando el mensaje no contiene nada más."""
        suggestions = self._career_name_suggestions()

        def said(phrases: tuple[str, ...]) -> bool:
            return _only(text, phrases, _COURTESY_WORDS)

        if said(_ABOUT):
            purpose = self._knowledge.institution.chatbot_purpose
            about = "Soy IngeChat 360°, el asistente virtual de las carreras de Ingeniería de la UNEFA."
            return BotReply(f"{about}\n\nMi propósito: {purpose}" if purpose else about, suggestions)
        if said(_HELP):
            return BotReply(
                "Puedo contarte sobre el pensum, el perfil del egresado, las salidas profesionales y "
                "la duración de cada carrera, además de requisitos de inscripción y otras preguntas "
                "frecuentes. Elige una opción o escribe tu pregunta.",
                suggestions,
            )
        if said(_THANKS) and "no" not in text.split():
            return BotReply("¡Con gusto! Si tienes otra duda sobre las carreras, aquí estoy.", suggestions)
        if said(_FAREWELLS):
            return BotReply("¡Hasta pronto! Mucho éxito en tu camino por la ingeniería.")
        if said(_GREETINGS):
            return BotReply("¡Hola! ¿Sobre qué carrera de Ingeniería te gustaría saber?", suggestions)
        return None


# ----------------------------------------------------------------- Auxiliares


def _strip_phrases(text: str, phrases: tuple[str, ...]) -> tuple[bool, str]:
    """Quita del texto todas las frases presentes (las más largas primero)."""
    found = False
    for phrase in sorted(phrases, key=len, reverse=True):
        prefix = phrase.endswith("*")
        stripped = remove_phrase(text, phrase.rstrip("*"), whole=not prefix)
        if stripped is not None:
            found, text = True, stripped
    return found, text


def _extract_topic(text: str) -> tuple[Topic | None, str]:
    """Tema del mensaje y el texto sin las frases que lo nombran."""
    for topic, phrases in _TOPIC_PHRASES.items():
        found, remainder = _strip_phrases(text, phrases)
        if found:
            return topic, remainder
    return None, text


def _leftover(text: str, extra_neutral: frozenset[str] = frozenset()) -> list[str]:
    """Palabras con significado que quedaron sin interpretar."""
    return [
        word
        for word in text.split()
        if len(word) > 1
        and word not in STOPWORDS
        and word not in _NEUTRAL_WORDS
        and word not in extra_neutral
    ]


def _only(text: str, phrases: tuple[str, ...], extra_neutral: frozenset[str]) -> bool:
    """Indica si el mensaje contiene alguna de las frases y nada más con significado."""
    found, remainder = _strip_phrases(text, phrases)
    return found and not _leftover(remainder, extra_neutral)


def _article(topic: Topic) -> str:
    return "las" if topic is Topic.CAREER_PATHS else "la" if topic in _FEMININE_TOPICS else "el"


_FEMININE_TOPICS = frozenset({Topic.DURATION, Topic.DESCRIPTION})


def _topic_suggestions(career: Career, exclude: Topic | None = None) -> tuple[Suggestion, ...]:
    return tuple(
        Suggestion(topic.value, f"{topic.value} de {career.short_name}")
        for topic in _SUGGESTED_TOPICS
        if topic is not exclude
    )


def _study_plan(career: Career) -> BotReply:
    if not career.study_plan:
        return BotReply(f"Aún no tengo el plan de estudios de {career.name}.")
    facts = []
    if career.curriculum_year:
        facts.append(f"Pensum vigente desde {career.curriculum_year}.")
    if career.duration:
        facts.append(f"Duración: {career.duration}.")
    if career.total_credits and not career.estimated:
        facts.append(f"Total declarado: {career.total_credits}.")

    sections: list[RecordSection] = []
    listed_credits = 0
    all_credits_known = True
    for period in career.study_plan:
        credits = [course.credits for course in period.courses]
        known = None not in credits
        all_credits_known = all_credits_known and known
        subtotal = sum(value for value in credits if value is not None)
        listed_credits += subtotal
        sections.append(
            RecordSection(
                period.label,
                tuple(
                    RecordRow(
                        course.name,
                        code=course.code or "",
                        value=str(course.credits) if course.credits is not None else "",
                    )
                    for course in period.courses
                ),
                summary=f"{subtotal} UC" if known else "",
            )
        )

    notes = []
    if all_credits_known:
        sections.append(RecordSection("Total listado", (), summary=f"{listed_credits} UC"))
        declared = _FIRST_NUMBER.search(career.total_credits)
        if declared and int(declared.group()) != listed_credits:
            # Los datos no cuadran: se dice, no se disimula.
            notes.append(
                f"El plan cargado lista {len(career.study_plan)} períodos y {listed_credits} UC; "
                f"el total declarado es {career.total_credits}."
            )
    if career.estimated:
        notes.append("Este plan es un resumen por etapas, no el pensum oficial.")
    notes.append("Para el pensum oficial y actualizado, consulta la coordinación de la carrera.")

    has_codes = any(row.code for section in sections for row in section.rows)
    return BotReply(
        " ".join(facts),
        title=f"Plan de estudios de {career.name}",
        sections=tuple(sections),
        footnote=" ".join(notes),
        column_headers=("Código", "Asignatura", "UC") if has_codes and all_credits_known else (),
    )


def _career_paths(career: Career) -> BotReply:
    if not career.career_paths:
        return BotReply(f"Aún no tengo las salidas profesionales de {career.name}.")
    rows = tuple(RecordRow(path) for path in career.career_paths)
    return BotReply(
        "Estos son algunos de los cargos y áreas donde puede desempeñarse el egresado.",
        sections=(RecordSection("Campo laboral", rows),),
    )


def _duration(career: Career) -> BotReply:
    if not career.duration:
        return BotReply(f"Aún no tengo la duración de {career.name}.")
    text = f"La carrera de {career.name} tiene una duración de {career.duration}."
    if career.total_credits:
        text += f"\nUnidades de crédito: {career.total_credits}."
    return BotReply(text)


def _profile(career: Career) -> BotReply:
    return BotReply(career.graduate_profile or f"Aún no tengo el perfil del egresado de {career.name}.")


def _description(career: Career) -> BotReply:
    return BotReply(career.description or f"Aún no tengo la descripción de {career.name}.", title=career.name)


_TOPIC_BUILDERS = {
    Topic.STUDY_PLAN: _study_plan,
    Topic.PROFILE: _profile,
    Topic.CAREER_PATHS: _career_paths,
    Topic.DURATION: _duration,
    Topic.DESCRIPTION: _description,
}
