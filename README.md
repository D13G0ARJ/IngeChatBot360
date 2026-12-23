<div align="center">

<img src="docs/banner.png" alt="IngeChat 360°: orientación universitaria con IA" width="100%">

</div>

# IngeChat 360° - UNEFA

**[▶ Probar la demo en vivo](https://inge-chat-bot360-nexts.vercel.app)**

![Python](https://img.shields.io/badge/Python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![Next.js](https://img.shields.io/badge/Next.js-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)

> Asistente que orienta a estudiantes sobre las carreras de Ingeniería de la **UNEFA, Núcleo Miranda, Sede Los Teques**: Sistemas, Mecánica, Telecomunicaciones y Eléctrica. Responde primero desde una base de conocimiento local y solo recurre a Google Gemini cuando la consulta lo necesita, lo que reduce el costo y el tiempo de respuesta.

El proyecto tiene dos ediciones que comparten la misma base de conocimiento (`data/`):

| Edición | Tecnología | Para qué |
|---|---|---|
| **Web** | Next.js (React), desplegada en Vercel | Usarla desde el navegador, sin instalar nada: [demo en vivo](https://inge-chat-bot360-nexts.vercel.app) |
| **Escritorio** | Python y CustomTkinter | Usarla en una PC, también sin conexión ni clave de IA |

| Web | Escritorio |
|---|---|
| ![IngeChat 360° respondiendo en el navegador](docs/captura.png) | ![Pensum de Ingeniería de Sistemas como tabla por semestre](docs/images/pensum.png) |

## Contenido

- [Qué hace](#qué-hace)
- [Edición web](#edición-web)
- [Edición de escritorio](#edición-de-escritorio)
- [Arquitectura](#arquitectura)
- [Base de conocimiento](#base-de-conocimiento)
- [Desarrollo](#desarrollo)
- [Limitaciones](#limitaciones)

## Qué hace

- **Pensum como tabla real**: código, asignatura y unidades de crédito por semestre.
- **Ficha de cada carrera**: descripción, perfil del egresado, salidas profesionales y duración.
- **Preguntas frecuentes**: requisitos de inscripción, becas, horarios, biblioteca virtual y más.
- **Memoria de contexto**: después de hablar de una carrera, «¿y cuánto dura?» se entiende sola.
- **Origen declarado**: cada respuesta indica si viene de los datos de la sede, de un resumen estimado o de la IA.
- **Prudente por diseño**: solo responde en local lo que entiende por completo; el resto va a la IA en lugar de arriesgar una respuesta equivocada.
- **Interfaz «Expediente académico»**: índice de carreras siempre visible, modo claro y oscuro, siguientes pasos sugeridos y copia de respuestas con clic derecho.

Esta lista describe la edición de escritorio, que es la más completa. La edición web sigue el mismo enfoque (datos locales primero, Gemini después) con una interfaz de chat más sencilla.

## Edición web

Interfaz en Next.js (React) con un endpoint de chat en `/api/chat`. Vercel no puede ejecutar una aplicación de escritorio, así que esta edición tiene su propia lógica en `app/api/chat/route.js`, que lee los mismos archivos de `data/`.

### Ejecutar en local

```bash
npm install
npm run dev
```

Luego abre `http://localhost:3000`. Necesita la variable de entorno `GEMINI_API_KEY` para las respuestas de IA.

### API

- `GET /api/chat`: estado y ejemplo de uso.
- `POST /api/chat`: responde usando los datos locales y Gemini.

```json
{
  "message": "¿Qué es Ingeniería de Sistemas?",
  "history": [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]
}
```

```bash
curl -X POST https://inge-chat-bot360-nexts.vercel.app/api/chat \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"Hola\",\"history\":[]}"
```

### Despliegue en Vercel

1. Importa el repositorio en Vercel.
2. En **Project Settings → Environment Variables**, agrega `GEMINI_API_KEY` y, si quieres otro modelo, `GEMINI_MODEL` (por defecto `models/gemini-flash-latest`).
3. Despliega.

## Edición de escritorio

| Inicio | Modo oscuro |
|---|---|
| ![Pantalla de inicio con la oferta académica](docs/images/inicio.png) | ![Ficha de una carrera en modo oscuro](docs/images/modo-oscuro.png) |

### Requisitos

- Python 3.10 o superior (con Tkinter, incluido en el instalador oficial).
- Opcional: una clave de la API de Gemini, gratuita en [Google AI Studio](https://aistudio.google.com/apikey).

### Instalación

```bash
git clone https://github.com/D13G0ARJ/IngeChatBot360.git
cd IngeChatBot360

python -m venv .venv
.venv\Scripts\activate        # En Linux o macOS: source .venv/bin/activate

pip install -r requirements.txt
```

Configura la IA (opcional): copia `.env.example` como `.env` y escribe tu clave.

```env
GEMINI_API_KEY=tu_clave
```

| Variable | Valor por defecto | Para qué sirve |
|---|---|---|
| `GEMINI_API_KEY` | vacío | Activa las respuestas de IA. Sin ella se usan solo los datos locales. |
| `GEMINI_MODEL` | `gemini-flash-latest` | Modelo de Gemini a consultar. |
| `GEMINI_TIMEOUT_SECONDS` | `30` | Tiempo máximo de espera por respuesta. |
| `INGECHAT_LOG_LEVEL` | `INFO` | Nivel de detalle del registro (`DEBUG`, `INFO`, `WARNING`). |

### Uso

```bash
python -m src
```

La columna izquierda mantiene a la vista las carreras y las dudas de admisión; al elegir una, la respuesta aparece a la derecha con sus siguientes pasos sugeridos. También puedes escribir cualquier pregunta, por ejemplo:

- «Pensum de Sistemas»
- «¿En qué puede trabajar un ingeniero mecánico?»
- «¿Hay becas?»
- «¿Y cuánto dura?» (usa la carrera de la que venías hablando)

| Acción | Cómo |
|---|---|
| Enviar | `Enter` |
| Conversación nueva | `Ctrl+N` o el botón «Nueva conversación» |
| Modo oscuro | `Ctrl+D` o el interruptor |
| Copiar una respuesta | Clic derecho sobre ella |

El indicador de la columna izquierda muestra el estado de la IA. Si dice «IA no disponible», revisa la clave en `.env`: la aplicación explica el motivo en la propia respuesta (clave rechazada, límite de consultas, sin conexión).

Para ver qué modelos admite tu clave:

```bash
python -m scripts.list_models
```

## Arquitectura

Esta sección describe la edición de escritorio (`src/`). La edición web vive en `app/` y es independiente del código Python.

El proyecto se divide en tres capas. Las dependencias van en una sola dirección: la interfaz conoce al núcleo, y el núcleo no conoce ni a la interfaz ni al proveedor de IA concreto.

```
src/
├── main.py                  Punto de entrada: compone las dependencias
├── config.py                Configuración leída de variables de entorno
├── logging_config.py        Registro centralizado
├── core/                    Dominio (sin interfaz ni red)
│   ├── models.py            BotReply, RecordSection, ReplySource
│   ├── text.py              Normalización, palabras clave, limpieza de Markdown
│   ├── knowledge_base.py    Carga y tipado de los JSON de data/
│   ├── local_responder.py   Reglas: carreras, temas, FAQs, institución
│   └── chatbot.py           ChatbotService: local primero, IA como respaldo
├── services/                Integraciones externas
│   ├── ai_client.py         Contrato AIClient y AIClientError
│   └── gemini_client.py     Implementación con el SDK google-genai
└── gui/                     Interfaz de escritorio (CustomTkinter)
    ├── app.py               ChatWindow: une los componentes con el servicio
    ├── theme.py             Sistema de diseño: colores, tipografía, medidas
    ├── assets.py            Logo, avatares e iconos
    └── widgets/             Franja lateral, expediente, tabla, campo de escritura
app/                         Edición web (Next.js): páginas y endpoint /api/chat
data/                        Base de conocimiento (carreras, FAQs, institución)
assets/images/               Escudo y avatares
tests/                       Pruebas automáticas (pytest)
scripts/list_models.py       Utilidad para listar modelos de Gemini
docs/images/                 Capturas usadas en este README
PRODUCT.md                   Contexto de producto: usuarios, propósito, compromisos de marca
DESIGN.md                    Sistema de diseño de la interfaz
```

### Cómo se responde un mensaje

1. **Carrera y tema** en el mismo mensaje (por ejemplo, «pensum de Sistemas»): respuesta local estructurada.
2. **Pregunta frecuente**: por sus `palabras_clave` o por varias coincidencias ponderadas, sin distinguir acentos ni plurales.
3. **Carrera a secas**: ficha resumida de la carrera.
4. **Información institucional**: misión, visión, nombre y ubicación.
5. **Seguimiento**: un tema sin carrera usa la carrera de la conversación, o pregunta cuál.
6. **IA**: todo lo demás se envía a Gemini junto con los datos locales como contexto verificado.

La regla que gobierna los pasos 1 a 5: si después de reconocer la carrera y el tema sobran palabras con significado («¿puedo trabajar mientras estudio Mecánica?»), el mensaje no se da por entendido y pasa a la IA.

Si la IA falla o no está configurada, el usuario recibe una explicación clara y la mejor respuesta local posible. La interfaz calcula las respuestas en un hilo aparte y las recibe por una cola, de modo que la ventana nunca se congela.

## Base de conocimiento

Las dos ediciones leen los mismos archivos de `data/`, así que una corrección sirve para ambas. No hace falta tocar el código:

- **Carreras**: edita o agrega `data/carreras/ingenieria_<nombre>.json`. En la edición de escritorio, una carrera nueva aparece sola en el índice.
- **Preguntas frecuentes**: agrega entradas a `data/faqs.json`. En `palabras_clave` van las palabras que por sí solas identifican la pregunta (por ejemplo, `becas`).
- **Institución**: edita `data/unefa_info.json`.

Estado actual de los datos, que conviene revisar con la coordinación:

- Mecánica, Telecomunicaciones y Eléctrica son resúmenes estimados; la aplicación los rotula como «Resumen estimado, sin verificar».
- El pensum de Sistemas cargado lista 9 semestres y 216 UC, pero la carrera declara 10 semestres y 224 UC. La aplicación muestra ambas cifras y lo advierte en la nota al pie en lugar de ocultarlo.
- `data/training_data.json` contiene ejemplos de preguntas y respuestas de referencia; la aplicación no lo usa.

El sistema de diseño de la interfaz está descrito en `DESIGN.md` y el contexto de producto en `PRODUCT.md`.

## Desarrollo

```bash
pip install -r requirements-dev.txt

python -m pytest          # Pruebas (incluye la interfaz real si hay entorno gráfico)
python -m ruff check .    # Análisis estático
python -m ruff format .   # Formato
```

Las pruebas no llaman a la API de Gemini: usan un cliente simulado. Cubren el enrutado de mensajes (incluidas decenas de preguntas que deben dejarse a la IA), la carga tolerante de los datos, el cliente de Gemini y la ventana real recorriendo una conversación.

Para añadir otro proveedor de IA basta con implementar el contrato `AIClient` de `src/services/ai_client.py` (`send` y `reset`) y pasarlo a `ChatbotService`.

## Limitaciones

- Solo cubre las cuatro carreras de Ingeniería de la sede.
- Es orientativo: no inscribe, no cobra y no sustituye a los canales oficiales.
- No tiene teléfonos, correos, costos ni fechas oficiales, y está instruido para no inventarlos.

## Autor

**Diego Rodriguez** - [D13G0ARJ](https://github.com/D13G0ARJ)

Desarrollado para la Universidad Nacional Experimental Politécnica de la Fuerza Armada Bolivariana (UNEFA), Núcleo Miranda, Sede Los Teques.
