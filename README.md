<div align="center">

<img src="docs/banner.png" alt="IngeChat 360°: orientación universitaria con IA" width="100%">

</div>

# IngeChat 360° - UNEFA 🤖

**[▶ Probar la demo en vivo](https://inge-chat-bot360-nexts.vercel.app)**

![Python](https://img.shields.io/badge/Python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![Next.js](https://img.shields.io/badge/Next.js-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)

![IngeChat 360° respondiendo en el navegador](docs/captura.png)

> Asistente que orienta a estudiantes sobre las carreras de Ingeniería. Responde primero desde una base de conocimiento local y solo recurre a Google Gemini cuando la consulta es compleja, lo que reduce el costo y el tiempo de respuesta.

## 📋 Descripción

**IngeChat 360°** es un chatbot inteligente especializado en proporcionar información detallada sobre las carreras de Ingeniería de la Universidad Nacional Experimental Politécnica de la Fuerza Armada Bolivariana (UNEFA), Núcleo Miranda, Sede Los Teques. 

El chatbot está diseñado para asistir a estudiantes actuales y futuros con consultas académicas y profesionales relacionadas con las cuatro carreras de ingeniería disponibles en la institución. 

## 🎯 Misión y Visión

### Misión
La UNEFA, a través de IngeChat 360°, busca modernizar y optimizar los procesos de divulgación de información académica y profesional, ofreciendo acceso inmediato, interactivo y personalizado a información clave sobre las carreras de Ingeniería. 

### Visión
IngeChat 360° posiciona a la UNEFA como una institución a la vanguardia en el uso estratégico de soluciones tecnológicas accesibles para la gestión educativa, modernizando la comunicación y orientación estudiantil. 

## 🏫 Carreras Disponibles

El chatbot proporciona información especializada sobre las siguientes carreras de ingeniería:

- **Ingeniería de Sistemas**
- **Ingeniería Mecánica** 
- **Ingeniería en Telecomunicaciones**
- **Ingeniería Eléctrica** 

## ✨ Características Principales

### Funcionalidades Iniciales
- **Descripción general de carreras**: Perfil del egresado, áreas de estudio y competencias
- **Plan de estudios**: Materias, pensum y duración de cada carrera
- **Áreas de especialización** disponibles
- **Salidas profesionales y campo laboral** detalladas
- **Requisitos y procesos de inscripción** (guía básica)
- **Actividades extracurriculares**: Grupos de investigación y proyectos estudiantiles 

### Capacidades Técnicas
- **Respuestas inteligentes híbridas**: Combina datos locales con IA de Google Gemini 
- **Interfaz gráfica moderna**: Desarrollada con CustomTkinter 
- **Modo claro/oscuro**: Cambio dinámico de tema 
- **Botones de respuesta rápida**: Navegación intuitiva 
- **Indicador de escritura animado**: Retroalimentación visual 

## 🏗️ Arquitectura del Sistema

### Estructura del Proyecto

```
IngeChatBot360/
├── src/
│   ├── core/
│   │   ├── chatbot_logic.py    # Lógica principal del chatbot
│   │   └── data_manager.py     # Gestión de datos locales
│   ├── gui/
│   │   ├── main_window.py      # Ventana principal
│   │   ├── chat_bubble.py      # Burbujas de chat
│   │   └── scrollable_frame.py # Marco desplazable
│   ├── utils/
│   │   ├── config.py           # Configuración
│   │   └── gemini_api.py       # API de Google Gemini
│   └── main.py                 # Punto de entrada
├── data/
│   ├── carreras/               # Información por carrera
│   ├── faqs.json              # Preguntas frecuentes
│   ├── training_data.json     # Datos de entrenamiento
│   └── unefa_info.json        # Información institucional
├── assets/
│   └── styles/                # Recursos visuales
└── list_models.py             # Utilidad para listar modelos
```

### Componentes Principales

#### 1. Motor de Lógica (`ChatbotLogic`)
Procesa los mensajes del usuario con un enfoque híbrido que prioriza los datos locales antes de consultar la IA. 

#### 2. Gestor de Datos (`DataManager`)
Administra la información local almacenada en archivos JSON, incluyendo carreras, FAQs e información institucional. 

#### 3. API de Gemini (`GeminiAPI`)
Integra con Google Gemini 1.5 Flash para respuestas inteligentes cuando no hay datos locales disponibles. 

#### 4. Interfaz Gráfica (`MainWindow`)
Proporciona una experiencia de usuario moderna y responsive con CustomTkinter. 

## 🛠️ Tecnologías Utilizadas

- **Python 3.x**: Lenguaje de programación principal
- **CustomTkinter**: Framework para interfaz gráfica moderna 
- **Google Generative AI (Gemini)**: Modelo de IA para respuestas inteligentes 
- **PIL (Pillow)**: Procesamiento de imágenes 
- **python-dotenv**: Gestión de variables de entorno 
- **JSON**: Almacenamiento de datos estructurados

## 🚀 Instalación y Configuración

### Prerrequisitos
- Python 3.8 o superior
- Clave API de Google Gemini

### Pasos de Instalación

1. **Clonar el repositorio**
   ```bash
   git clone https://github.com/D13G0ARJ/IngeChatBot360.git
   cd IngeChatBot360
   ```

2. **Instalar dependencias**
   ```bash
   pip install customtkinter pillow google-generativeai python-dotenv
   ```

3. **Configurar variables de entorno**
   Crear un archivo `.env` en la raíz del proyecto:
   ```env
   GEMINI_API_KEY=tu_clave_api_aqui
   ``` 

4. **Verificar modelos disponibles** (opcional)
   ```bash
   python list_models.py
   ``` 

## 🎮 Uso

### Ejecutar la aplicación

python src/main.py

## 🌐 UI Web (React / Next.js)

Se agregó una UI web profesional construida con **Next.js (React)**.

### Ejecutar en local (web)

```bash
npm install
npm run dev
```

Luego abre `http://localhost:3000`.

### Cómo se conecta con la IA

La UI web llama a `POST /api/chat` (API Route de Next.js) con un JSON como:

```json
{
   "message": "Hola",
   "history": [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]
}
```

## ▲ Despliegue en Vercel

Este proyecto original es una app de escritorio (CustomTkinter). Vercel no puede ejecutar una GUI de escritorio, así que para desplegarlo se agregó una **UI web (Next.js/React)** y un endpoint de chat en `/api/chat`.

### Endpoint

- `GET /api/chat` → estado y ejemplo
- `POST /api/chat` → responde usando datos locales + Gemini

Body ejemplo:

```json
{ "message": "¿Qué es Ingeniería de Sistemas?", "history": [] }
```

### Configuración en Vercel

1. Importa el repositorio en Vercel.
2. En **Project Settings → Environment Variables**, agrega:
    - `GEMINI_API_KEY` = tu clave
   - (Opcional) `GEMINI_MODEL` = `models/gemini-flash-latest`
3. Deploy.

### Probar en producción

```bash
curl -X POST https://<tu-app>.vercel.app/api/chat \
   -H "Content-Type: application/json" \
   -d "{\"message\":\"Hola\",\"history\":[] }"
```




### Funcionalidades de la Interfaz

#### Controles Principales
- **Campo de texto**: Para escribir mensajes al chatbot
- **Botón Enviar**: Envía el mensaje (también con Enter)
- **Botón Reiniciar Chat**: Inicia una nueva sesión 
- **Switch Modo Oscuro/Claro**: Cambia el tema visual 

#### Botones de Respuesta Rápida
El sistema incluye botones contextuales que aparecen automáticamente para facilitar la navegación:
- Después del mensaje de bienvenida: opciones de carreras y requisitos
- Para carreras específicas: pensum, perfil del egresado, salidas profesionales 

### Ejemplos de Consultas

- "¿Qué es Ingeniería de Sistemas?"
- "Cuéntame sobre el plan de estudios de Mecánica"
- "¿Cuáles son las salidas profesionales de Telecomunicaciones?"
- "¿Cuál es la duración de Ingeniería Eléctrica?"
- "¿Cuáles son los requisitos de inscripción?"

## 🧠 Lógica de Funcionamiento

### Procesamiento de Mensajes
El chatbot utiliza un sistema de priorización inteligente:

1. **Búsqueda en FAQs locales**: Respuestas rápidas para preguntas frecuentes 
2. **Información de carreras**: Búsqueda por palabras clave específicas 
3. **Información institucional**: Datos generales de la UNEFA 
4. **Consulta a Gemini**: Para preguntas no cubiertas localmente 

### Palabras Clave Reconocidas
El sistema reconoce automáticamente términos relacionados con:
- Nombres de carreras: "sistemas", "mecanica", "telecomunicaciones", "electrica"
- Consultas específicas: "plan de estudio", "pensum", "perfil", "salidas profesionales", "duracion"
- Información institucional: "contacto", "mision", "vision", "ubicacion" 

## 📊 Limitaciones Actuales

- **Alcance específico**: Centrado únicamente en las cuatro carreras de ingeniería de la UNEFA
- **Sin funcionalidades transaccionales**: No permite inscripciones directas o pagos
- **Interacción estructurada**: Basada en patrones predefinidos, aunque busca naturalidad 

## 🔮 Futuras Mejoras

### Recomendaciones de Desarrollo
- **Sistema de mantenimiento**: Plan de actualización periódica del contenido
- **Gestión dinámica**: Sistema similar a QR dinámicos para contenido
- **Funcionalidades avanzadas**: 
  - FAQs mejorados
  - Enlaces a recursos universitarios
  - Sistema de citas con orientadores
- **Integración institucional**: Conexión con líneas de investigación de la UNEFA 

## 📝 Logging y Depuración

El sistema incluye logging detallado para monitoreo:
- Registro de respuestas obtenidas de datos locales vs. Gemini
- Seguimiento de errores en la comunicación con la API
- Información sobre la carga de datos al inicializar 

## 🤝 Contribución

### Cómo Contribuir
1. Fork del repositorio
2. Crear una rama para la nueva característica
3. Realizar cambios y pruebas
4. Enviar Pull Request con descripción detallada

### Áreas de Mejora
- Expansión de la base de datos de carreras
- Mejoras en la interfaz de usuario
- Optimización del procesamiento de lenguaje natural
- Integración con sistemas universitarios adicionales

## 📄 Licencia

Este proyecto es desarrollado para la UNEFA Núcleo Miranda, Sede Los Teques, como parte de las iniciativas de modernización tecnológica educativa.

## 👨‍💻 Autor

  - **Diego Rodriguez** - [D13G0ARJ](https://github.com/D13G0ARJ)

## 👥 Créditos

Desarrollado para la **Universidad Nacional Experimental Politécnica de la Fuerza Armada Bolivariana (UNEFA)**, Núcleo Miranda, Sede Los Teques, como parte del proyecto de modernización de la gestión educativa y orientación estudiantil.

---

**IngeChat 360°** - *Revolucionando la orientación académica en ingeniería* 🚀

## Notes

Este README ha sido generado basándose en el análisis completo del código fuente del chatbot. El proyecto muestra una arquitectura bien estructurada que combina datos locales con inteligencia artificial para proporcionar respuestas precisas y contextuales sobre las carreras de ingeniería de la UNEFA. La aplicación utiliza una interfaz moderna con CustomTkinter y está diseñada con un enfoque modular que facilita el mantenimiento y las futuras expansiones.
