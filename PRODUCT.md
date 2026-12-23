# Product

<!-- impeccable:product-schema 1 -->

## Platform

desktop (aplicación de escritorio en Python con CustomTkinter; no es web ni móvil)

## Users

Aspirantes (bachilleres que evalúan qué ingeniería estudiar) y estudiantes activos de la UNEFA, Núcleo Miranda, Sede Los Teques. Cada uno usa la aplicación en su propia PC o laptop, en sesiones cortas, para resolver una duda concreta sobre una carrera. Confirmado por el autor el 2026-12-23.

## Product Purpose

IngeChat 360° responde consultas académicas y profesionales sobre las cuatro carreras de Ingeniería de la sede (Sistemas, Mecánica, Telecomunicaciones y Eléctrica): pensum, perfil del egresado, salidas profesionales, duración y requisitos de inscripción. El éxito es que la persona obtenga la respuesta en uno o dos pasos, sin tener que ir a una oficina.

## Positioning

Responde primero con datos locales verificados de la sede (archivos JSON en `data/`) y solo recurre a la IA generativa (Google Gemini) para lo que esos datos no cubren. Funciona aunque no haya IA ni conexión.

## Operating Context

Conversación de chat de una sola ventana. El recorrido habitual es: elegir una carrera, pedir un tema (pensum, perfil, salidas, duración) y encadenar preguntas de seguimiento con los botones de respuesta rápida. Las respuestas de pensum son largas (hasta nueve semestres).

## Capabilities and Constraints

- Respuestas locales por reglas, preguntas frecuentes e información institucional; IA como respaldo.
- Recuerda la carrera de la que se habla dentro de la conversación.
- Modo claro y modo oscuro; botón para empezar una conversación nueva.
- Límite técnico: CustomTkinter no ofrece sombras, desenfoque, degradados ni transiciones nativas; las etiquetas son texto plano (sin negritas parciales).
- Sin funciones transaccionales (no inscribe ni cobra). Los datos de Mecánica, Telecomunicaciones y Eléctrica son resúmenes estimados.

## Brand Commitments

Obligatorios, confirmados por el autor: el azul institucional de la UNEFA, el escudo de la UNEFA (`assets/images/logo_unefa.png`), la mascota robot como imagen del bot (`assets/images/bot_avatar.png`) y el nombre «IngeChat 360°». Interfaz en español.

## Evidence on Hand

Datos reales en `data/carreras/*.json`, `data/faqs.json` y `data/unefa_info.json`. No hay teléfonos, correos, costos ni fechas oficiales: no deben inventarse.

## Product Principles

1. El dato verificado va antes que la respuesta generada.
2. Cada respuesta deja a la vista el siguiente paso útil.
3. La aplicación nunca se queda sin responder: sin IA, sigue orientando con lo local.
4. La información es orientativa y remite a los canales oficiales para lo que no sabe.
