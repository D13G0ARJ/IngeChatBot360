---
name: IngeChat 360°
description: Expediente académico de la UNEFA en una ventana de escritorio (Python + CustomTkinter).
colors:
  accent: "#1554BE"
  accent-dark: "#2A6DDC"
  accent-hover: "#10449C"
  accent-hover-dark: "#3D7DE8"
  accent-text: "#1554BE"
  accent-text-dark: "#8DB8FF"
  on-accent: "#FBFCFE"
  rail: "#0B2E5F"
  rail-dark: "#0C2547"
  rail-hover: "#123B76"
  rail-hover-dark: "#13315C"
  rail-selected: "#1A4A91"
  rail-selected-dark: "#1A3F74"
  rail-line: "#2A5596"
  rail-line-dark: "#234672"
  rail-text: "#F3F6FB"
  rail-text-dark: "#EAF0F8"
  rail-text-muted: "#AFC3E0"
  rail-text-muted-dark: "#9DB1CE"
  paper: "#F5F7FA"
  paper-dark: "#0E151F"
  surface: "#FCFDFE"
  surface-dark: "#141D2A"
  surface-tint: "#EBF0F7"
  surface-tint-dark: "#1A2535"
  line: "#D3DBE6"
  line-dark: "#273548"
  line-strong: "#77879D"
  line-strong-dark: "#5D7290"
  text: "#16202E"
  text-dark: "#E4EAF2"
  text-muted: "#55667D"
  text-muted-dark: "#94A4B9"
  disabled: "#B5C0CF"
  disabled-dark: "#33435A"
  skeleton: "#E1E7EF"
  skeleton-dark: "#1E2A3B"
  skeleton-pulse: "#CDD6E2"
  skeleton-pulse-dark: "#2A394E"
  status-ok: "#46C98B"
  status-off: "#E9B04A"
typography:
  wordmark:
    fontFamily: "Segoe UI, SF Pro Text, Helvetica Neue, Noto Sans, DejaVu Sans, Arial"
    fontSize: "19px"
    fontWeight: 700
  context-title:
    fontFamily: "Segoe UI, SF Pro Text, Helvetica Neue, Noto Sans, DejaVu Sans, Arial"
    fontSize: "17px"
    fontWeight: 700
  entry-title:
    fontFamily: "Segoe UI, SF Pro Text, Helvetica Neue, Noto Sans, DejaVu Sans, Arial"
    fontSize: "15px"
    fontWeight: 700
  body:
    fontFamily: "Segoe UI, SF Pro Text, Helvetica Neue, Noto Sans, DejaVu Sans, Arial"
    fontSize: "13px"
    fontWeight: 400
  body-strong:
    fontFamily: "Segoe UI, SF Pro Text, Helvetica Neue, Noto Sans, DejaVu Sans, Arial"
    fontSize: "13px"
    fontWeight: 700
  label:
    fontFamily: "Segoe UI, SF Pro Text, Helvetica Neue, Noto Sans, DejaVu Sans, Arial"
    fontSize: "12px"
    fontWeight: 400
  label-strong:
    fontFamily: "Segoe UI, SF Pro Text, Helvetica Neue, Noto Sans, DejaVu Sans, Arial"
    fontSize: "12px"
    fontWeight: 700
  micro:
    fontFamily: "Segoe UI, SF Pro Text, Helvetica Neue, Noto Sans, DejaVu Sans, Arial"
    fontSize: "11px"
    fontWeight: 400
  micro-strong:
    fontFamily: "Segoe UI, SF Pro Text, Helvetica Neue, Noto Sans, DejaVu Sans, Arial"
    fontSize: "11px"
    fontWeight: 700
rounded:
  md: "8px"
  inner: "6px"
  full: "9999px"
spacing:
  gap: "8px"
  avatar-gap: "12px"
  cell: "14px"
  column-gap: "18px"
  rail-padding: "20px"
  gutter: "28px"
components:
  rail:
    backgroundColor: "{colors.rail}"
    textColor: "{colors.rail-text}"
    width: "236px"
  rail-item:
    backgroundColor: "transparent"
    textColor: "{colors.rail-text}"
    typography: "{typography.body}"
    rounded: "{rounded.md}"
    height: "36px"
  rail-item-hover:
    backgroundColor: "{colors.rail-hover}"
  rail-item-selected:
    backgroundColor: "{colors.rail-selected}"
    typography: "{typography.body-strong}"
  button-rail-outline:
    backgroundColor: "transparent"
    textColor: "{colors.rail-text}"
    typography: "{typography.body-strong}"
    rounded: "{rounded.md}"
    height: "38px"
  button-rail-outline-hover:
    backgroundColor: "{colors.rail-hover}"
  button-send:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.on-accent}"
    rounded: "{rounded.inner}"
    size: "36px"
  button-send-hover:
    backgroundColor: "{colors.accent-hover}"
  button-send-disabled:
    backgroundColor: "{colors.disabled}"
  quick-reply:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.accent-text}"
    typography: "{typography.label-strong}"
    rounded: "{rounded.md}"
    padding: "0 14px"
    height: "32px"
  quick-reply-hover:
    backgroundColor: "{colors.surface-tint}"
  composer-field:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text}"
    typography: "{typography.body}"
    rounded: "{rounded.md}"
    padding: "6px"
  context-bar:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text}"
    typography: "{typography.context-title}"
    padding: "14px 28px 13px"
  user-entry:
    backgroundColor: "{colors.surface-tint}"
    textColor: "{colors.text}"
    typography: "{typography.body}"
    rounded: "{rounded.md}"
    padding: "8px 14px"
  record-table:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text}"
    typography: "{typography.body}"
    rounded: "{rounded.md}"
    padding: "10px 14px"
  avatar:
    rounded: "{rounded.full}"
    size: "32px"
  status-dot:
    rounded: "{rounded.full}"
    size: "8px"
---

# Design System: IngeChat 360°

Documento derivado de la interfaz construida (`src/gui/`), no de un plan previo. Los tokens del encabezado YAML son normativos; en el código viven como constantes de `src/gui/theme.py`, que es la única fuente de color, tipografía y medidas. La plataforma es CustomTkinter: no hay CSS, y las unidades son píxeles lógicos que el toolkit escala según la pantalla.

## Overview

**Creative North Star: "Expediente académico"**

La ventana se lee como el expediente oficial de notas de la UNEFA y no como una aplicación de mensajería. Una franja institucional azul marino fija a la izquierda hace de membrete (escudo, nombre, sede) y de índice; a la derecha, sobre papel frío casi blanco, cada respuesta es un asiento del expediente con título, origen declarado y, cuando hay cifras, una tabla de columnas fijas.

La densidad es de documento de trabajo: texto de 13 px, tablas compactas, separación por líneas de 1 px. No hay sombras, desenfoque, degradados ni opacidad, porque el toolkit no los ofrece y el mundo no los necesita. El azul UNEFA aparece solo donde se puede actuar o donde algo está seleccionado; el resto es neutro frío.

Compromisos de marca obligatorios: el azul institucional de la UNEFA, el escudo (`assets/images/logo_unefa.png`), la mascota robot como avatar del asistente (`assets/images/bot_avatar.png`) y el nombre «IngeChat 360°». La interfaz está en español.

**Key Characteristics:**
- Franja institucional fija de 236 px con membrete e índice de carreras siempre visible.
- Asientos con origen declarado: toda respuesta dice de dónde sale.
- Tabla de expediente con columnas fijas: código, descripción, valor.
- Un solo acento (azul UNEFA) reservado a acciones, selección y estado.
- Líneas de 1 px en lugar de sombras; un radio de 8 px para superficies y controles.
- Modo claro y modo oscuro por pares de color.

## Colors

Paleta de neutros fríos con un único acento azul; todos los colores de tema son pares `(claro, oscuro)` que CustomTkinter resuelve solo.

Cada constante de `theme.py` corresponde a dos claves del encabezado: la clave simple es el valor claro y la clave con sufijo `-dark` es el valor oscuro.

| Constante (`theme.`) | Clave | Uso en la interfaz |
| --- | --- | --- |
| `ACCENT` | `accent` | Relleno del botón de enviar, borde del campo con foco, punto de origen «Respuesta generada por IA», avatar sustituto. |
| `ACCENT_HOVER` | `accent-hover` | Hover del botón de enviar; pista encendida del interruptor de modo oscuro. |
| `ACCENT_TEXT` | `accent-text` | Acento usado como texto sobre papel o superficie: rótulo de los botones de siguiente paso. En oscuro es más claro que el relleno para conservar contraste. |
| `ON_ACCENT` | `on-accent` | Icono sobre el relleno de acento. Mismo valor en ambos modos. |
| `RAIL` | `rail` | Fondo de la franja institucional. |
| `RAIL_HOVER` | `rail-hover` | Hover de los elementos del índice y de «Nueva conversación». |
| `RAIL_SELECTED` | `rail-selected` | Fondo de la carrera activa en el índice. |
| `RAIL_LINE` | `rail-line` | Líneas dentro de la franja, costura vertical franja/papel, pista apagada del interruptor. |
| `RAIL_TEXT` | `rail-text` | Texto principal de la franja, pulgar del interruptor. |
| `RAIL_TEXT_MUTED` | `rail-text-muted` | Sede, rótulos de grupo, texto de estado de la IA, borde de «Nueva conversación». |
| `PAPER` | `paper` | Fondo de la ventana, del expediente y de la zona de escritura. |
| `SURFACE` | `surface` | Franja de contexto, tabla de expediente, campo de escritura, botones de siguiente paso. |
| `SURFACE_TINT` | `surface-tint` | Nota del mensaje de la persona; hover de los botones de siguiente paso. |
| `LINE` | `line` | Líneas de 1 px entre superficies, borde de tabla y de nota, pulgar de la barra de desplazamiento. |
| `LINE_STRONG` | `line-strong` | Contorno de controles interactivos: campo de escritura y botones de siguiente paso. |
| `TEXT` | `text` | Texto de lectura, títulos, celdas de tabla. |
| `TEXT_MUTED` | `text-muted` | Origen, notas al pie, cabeceras de columna, detalle de contexto, texto de ayuda y aviso. |
| `DISABLED` | `disabled` | Relleno del botón de enviar mientras llega una respuesta. |
| `SKELETON`, `SKELETON_PULSE` | `skeleton`, `skeleton-pulse` | Barras del marcador de carga, en reposo y en pulso. |
| `STATUS_OK`, `STATUS_OFF` | `status-ok`, `status-off` | Puntos de estado. Valor único, no par. |

### Primary
- **Azul UNEFA** (`accent`, `accent-hover`, `accent-text`): el único acento. Se aplica a la acción principal (enviar), al foco del campo, al rótulo de los botones de siguiente paso y al punto que marca una respuesta generada por IA.

### Neutral
- **Azul marino institucional** (`rail` y su familia): la franja lateral. Es identidad de marca, no acento: no se usa fuera de la franja.
- **Papel frío** (`paper`): el fondo sobre el que se lee.
- **Superficie** (`surface`): un paso más clara que el papel en modo claro y un paso más clara que el fondo en modo oscuro; delimita lo que es documento o control.
- **Tinte de superficie** (`surface-tint`): la nota de la persona y el hover.
- **Tinta** (`text`) y **tinta atenuada** (`text-muted`): dos niveles de texto, nada más.
- **Línea** (`line`) y **línea fuerte** (`line-strong`): la primera separa, la segunda contornea lo que se puede pulsar o rellenar.

Contraste medido sobre los valores del encabezado (claro / oscuro): tinta sobre papel 15,3 / 15,1; tinta atenuada sobre papel 5,5 / 7,2; rótulo de acento sobre superficie 6,8 / 8,4; icono sobre acento 6,7 / 4,7; texto de la franja 12,4 / 13,4; texto atenuado de la franja 7,5 / 7,0.

### Named Rules

**La regla del acento reservado.** El azul UNEFA se usa solo en acciones, selección y estado. Si un elemento no se puede pulsar, no está seleccionado y no informa un estado, no lleva azul.

**La regla de la nota neutra.** El mensaje de la persona es una nota de `surface-tint` con borde `line`, alineada a la derecha. Nunca es una burbuja de acento.

**La regla del estado real.** `status-ok` y `status-off` solo acompañan un estado verdadero del sistema (IA disponible o no, dato estimado, respuesta de respaldo). No se usan como decoración ni como categoría.

**La regla del par.** Todo color nuevo se declara en `theme.py` como par `(claro, oscuro)`. Un literal hexadecimal dentro de un widget es un defecto.

## Typography

**Display Font:** Segoe UI (con SF Pro Text, Helvetica Neue, Noto Sans, DejaVu Sans, Arial y, si ninguna existe, `TkDefaultFont`)
**Body Font:** la misma familia

**Character:** una sola familia de interfaz del sistema en dos pesos (normal y negrita). La jerarquía sale del tamaño, el peso y el color atenuado, no de un segundo tipo de letra.

Las fuentes se piden siempre con `theme.font(tamaño, peso)`, que resuelve la familia disponible y exige que la ventana ya exista.

### Hierarchy
- **Wordmark** (negrita, 19 px, etiqueta de 26 px de alto): solo el nombre «IngeChat 360°» en el membrete.
- **Título de contexto** (negrita, 17 px, 24 px de alto): la carrera activa en la franja de contexto.
- **Título de asiento** (negrita, 15 px): encabeza cada respuesta del asistente.
- **Cuerpo** (normal, 13 px): texto de respuesta, celdas de tabla, índice, nota de la persona, campo de escritura. En negrita marca la carrera seleccionada y «Nueva conversación».
- **Etiqueta** (normal, 12 px, 18 px de alto): origen del asiento, sede, estado de la IA, detalle de contexto, nota al pie, texto del marcador de carga. En negrita: título y subtotal de cada bloque de tabla, rótulo de los botones de siguiente paso.
- **Micro** (normal, 11 px, 16 px de alto): aviso bajo el campo de escritura. En negrita: rótulos de grupo del índice («Carreras», «Admisión») y cabeceras de columna de la tabla.

El texto de lectura se ajusta al ancho de la columna de lectura (ver Layout), no a un número de caracteres.

### Named Rules

**La regla de los seis tamaños.** La escala es 11, 12, 13, 15, 17 y 19 px. No se añade un tamaño intermedio; si algo no encaja, se cambia de peso o de color.

**La regla del rótulo funcional.** El 11 px en negrita solo nombra un grupo de filas o de elementos (un grupo del índice, las columnas de una tabla). No se coloca como antetítulo sobre un título.

**La regla del texto plano.** Las etiquetas de CustomTkinter no admiten negrita parcial. El énfasis se obtiene separando el contenido en etiquetas distintas (título, cuerpo, nota al pie), no con marcas dentro del texto.

## Layout

Dos columnas, sin rejilla: la franja institucional fija y el área del expediente, que ocupa el resto.

- **Ventana:** 1080 x 760 px al abrir (`WINDOW_SIZE`), mínimo 900 x 640 px (`WINDOW_MIN_SIZE`). La franja no se colapsa por debajo de ese mínimo; no hay puntos de quiebre.
- **Franja:** 236 px de ancho fijo (`RAIL_WIDTH`), `pack_propagate(False)`. Margen interior de 20 px; los elementos del índice sangran a 10 px para que su fondo de hover y selección sobresalga del texto. Costura vertical de 1 px en `rail-line` entre la franja y el papel.
- **Área del expediente, de arriba abajo:** franja de contexto, expediente desplazable (ocupa el alto restante) y zona de escritura anclada abajo. Las tres comparten el margen lateral de 28 px (`GUTTER`).
- **Columna de lectura:** entre 420 y 700 px (`MEASURE_MIN`, `MEASURE_MAX`). Se calcula al redimensionar como ancho disponible menos dos márgenes de 28 px, la sangría del avatar (44 px) y 34 px de barra de desplazamiento; un cambio menor de 8 px se ignora. La columna queda alineada a la izquierda, no centrada.
- **Sangría del cuerpo:** 44 px (avatar de 32 px más 12 px). Título, texto, tabla, nota al pie y botones de siguiente paso comparten ese borde izquierdo.
- **Ritmo vertical:** 22 px sobre un asiento del asistente, 26 px sobre una nota de la persona, 14 px sobre los botones de siguiente paso; dentro del asiento, 6 px del título al texto, 12 px a la tabla y 10 px a la nota al pie.
- **Separaciones recurrentes:** 8 px entre botones, 14 px de relleno de celda, 18 px entre columnas de tabla.

Atajos de teclado de la ventana: Enter envía, Ctrl+N abre una conversación nueva, Ctrl+D alterna el modo oscuro. Clic derecho sobre un asiento ofrece «Copiar».

### Named Rules

**La regla de la franja fija.** La franja mide siempre 236 px y contiene siempre el membrete, el índice y los controles globales. El contenido cambia a su derecha; ella no.

**La regla de la medida.** Ningún texto de lectura supera 700 px de ancho ni baja de 420 px. Todo widget nuevo dentro del expediente implementa `set_measure` y reajusta su `wraplength`.

## Elevation & Depth

Sistema plano. No hay sombras, desenfoque, degradados ni opacidad: CustomTkinter no los ofrece. La profundidad se expresa con tres recursos: el cambio de tono entre papel y superficie, las líneas de 1 px y el contorno de 1 px de los controles.

### Named Rules

**La regla de la línea de 1 px.** Las superficies se separan con `theme.hairline(...)`, nunca con un marco suelto. Un `CTkFrame` de 1 px no dibuja nada porque el toolkit redondea el alto a par; `hairline` aplica el color también a `bg_color`, que sí ocupa el píxel.

**La regla de las dos líneas.** `line` separa contenido; `line-strong` contornea lo que se pulsa o se rellena. No se usa `line-strong` para dividir secciones.

## Shapes

- **Radio de 8 px** (`RADIUS`) en superficies y controles: elementos del índice, «Nueva conversación», tabla de expediente, nota de la persona, campo de escritura, botones de siguiente paso.
- **Radio interior de 6 px** (`RADIUS - 2`) solo para lo que va anidado dentro del campo de escritura: la entrada de texto y el botón de enviar.
- **Radio 0** en las bandas estructurales: franja, franja de contexto, zona de escritura, expediente.
- **Círculo completo** solo en el avatar (32 px), el punto de estado (8 px) y las barras del marcador de carga (10 px de alto).
- **Bordes de 1 px** siempre; no hay bordes más gruesos ni bordes laterales de color.

Imágenes (`src/gui/assets.py`): el escudo se muestra a 52 px de alto con su proporción original; el avatar del asistente es un recorte circular de la cabeza de la mascota (74 % del ancho, desde arriba) sobre un disco claro, dibujado a 4x y reducido para suavizar el borde; el icono de enviar es un avión de papel dibujado con Pillow a 16 px. Si falta un archivo, se usa un sustituto dibujado (letra sobre disco de acento) y la ventana abre igual.

### Named Rules

**La regla del indicador dibujado.** Los indicadores de estado y los iconos se dibujan (`theme.dot`, Pillow). No se usan caracteres de texto como icono ni como punto de estado.

## Components

### Franja institucional (`widgets/rail.py`)
- **Membrete:** escudo a la izquierda; a su derecha el nombre (wordmark) y la sede en dos líneas (etiqueta, `rail-text-muted`). Debajo, una línea `rail-line`.
- **Índice:** rótulo de grupo (micro en negrita, `rail-text-muted`) y debajo un botón por carrera o atajo. Cada botón mide 36 px de alto, texto alineado a la izquierda, fondo transparente, hover `rail-hover`, 1 px de separación vertical.
- **Seleccionado:** fondo `rail-selected` y texto en negrita. La selección refleja la carrera de la que trata la conversación, no el último clic.
- **Controles globales, anclados abajo:** línea `rail-line`; punto de 8 px más texto de estado de la IA; interruptor «Modo oscuro»; botón «Nueva conversación».
- **Estado de la IA:** punto `status-ok` con «IA disponible»; punto `status-off` con «IA no disponible» o «Solo datos de la sede».
- **«Nueva conversación»:** botón de contorno, 38 px de alto, fondo transparente, borde de 1 px `rail-text-muted`, texto `rail-text` en negrita, hover `rail-hover`.

### Franja de contexto (`widgets/context_bar.py`)
- Fondo `surface`, radio 0, línea `line` en el borde inferior.
- Título de contexto con la carrera activa; debajo, una línea de datos en etiqueta atenuada (régimen, duración, unidades de crédito) separados por comas.
- Sin carrera activa: «Orientación académica» y una instrucción de una línea.

### Asiento del asistente (`widgets/entries.py`, `BotEntry`)
- **Estructura:** avatar de 32 px arriba a la izquierda; a 12 px, el cuerpo. Sin marco ni fondo: el asiento se apoya directo en el papel.
- **Cabecera:** título de asiento a la izquierda y origen a la derecha en la misma línea. El título reserva 230 px para el origen al ajustar líneas. Si el asiento no tiene título, el origen ocupa su lugar a la izquierda.
- **Origen declarado:** etiqueta atenuada con uno de cuatro textos. Los orígenes que no son el predeterminado llevan delante un punto dibujado de 8 px.

| Origen | Texto | Punto |
| --- | --- | --- |
| Datos locales verificados | «Datos de la sede» | sin punto |
| Datos locales estimados | «Resumen estimado, sin verificar» | `status-off` |
| IA generativa | «Respuesta generada por IA» | `accent` |
| IA caída, se responde con lo local | «IA no disponible, datos de la sede» | `status-off` |

- **Cuerpo:** texto (cuerpo, `text`), tabla de expediente opcional y nota al pie opcional (etiqueta, `text-muted`).
- **Entrada:** el asiento sube 18 px a su sitio en 6 pasos de 16 ms. Es la única animación de entrada.

### Nota de la persona (`widgets/entries.py`, `UserEntry`)
- Bloque alineado a la derecha de la columna de lectura, fondo `surface-tint`, borde de 1 px `line`, radio de 8 px, relleno de 14 px horizontal y 8 px vertical.
- Texto en cuerpo, `text`; se ajusta al 78 % de la columna de lectura. Sin avatar.

### Tabla de expediente (`widgets/record_table.py`)
- **Marco:** fondo `surface`, borde de 1 px `line`, radio de 8 px.
- **Columnas fijas:** código (izquierda), descripción (izquierda, ocupa el resto) y valor (derecha). El ancho de código y de valor se mide una vez sobre todas las filas y es el mismo en todos los bloques. Una columna sin datos en un bloque se omite.
- **Fila de cabecera:** solo cuando se reciben exactamente tres nombres de columna; micro en negrita, `text-muted`.
- **Bloque por sección:** separado del anterior por una línea `line`; título a la izquierda y subtotal a la derecha, ambos en etiqueta negrita. Un bloque sin filas es una sola línea y sirve de total de cierre.
- **Filas:** cada columna es una única etiqueta multilínea con la misma fuente de 13 px, de modo que las filas quedan alineadas entre columnas y el bloque cuesta tres widgets.
- Relleno de celda de 14 px; 18 px entre columnas.

### Botones de siguiente paso (`widgets/quick_replies.py`)
- Botones de contorno de 32 px de alto: fondo `surface`, borde de 1 px `line-strong`, radio de 8 px, rótulo en etiqueta negrita `accent-text`, hover `surface-tint`.
- El ancho es el del texto más 28 px. Se reparten en filas según la columna de lectura, con 8 px de separación.
- Aparecen bajo el último asiento, alineados con la sangría del cuerpo, 220 ms después de la respuesta. Se retiran al enviar otro mensaje.

### Marcador de carga (`widgets/skeleton.py`)
- Tiene la forma de un asiento: avatar, la etiqueta «IngeChat 360° está consultando» y tres barras de 10 px de alto y 300, 210 y 250 px de ancho en `skeleton`.
- Una barra a la vez pasa a `skeleton-pulse` cada 420 ms.

### Zona de escritura (`widgets/composer.py`)
- Banda de fondo `paper` con una línea `line` arriba.
- **Campo:** fondo `surface`, borde de 1 px `line-strong`, radio de 8 px. Dentro, la entrada sin borde (36 px de alto, texto de ayuda en `text-muted`) y el botón de enviar a la derecha.
- **Foco:** el borde del campo pasa a `accent` mientras la entrada tiene el foco.
- **Enviar:** botón cuadrado de 36 px, relleno `accent`, hover `accent-hover`, icono de avión de papel en `on-accent`. Es la acción principal de la ventana y el único relleno de acento.
- **Bloqueado:** mientras llega una respuesta el botón pasa a `disabled`; se puede seguir escribiendo.
- **Aviso:** una línea en micro, `text-muted`, bajo el campo.

### Barra de desplazamiento del expediente (`widgets/transcript.py`)
- Pulgar en `line`. Al añadir un asiento, la vista baja al final; si el asiento es más alto que la vista, lo muestra desde su inicio.

## Do's and Don'ts

Trampas de CustomTkinter comprobadas en esta construcción, y límites aceptados.

Límites aceptados (no son defectos que corregir): los botones de CustomTkinter no dibujan anillo de foco de teclado; no hay sombras, desenfoque ni opacidad; el avatar del asistente es un recorte circular de la cabeza de la mascota, no la figura completa.

### Do:
- **Toma** todo color, tamaño de letra y medida de `src/gui/theme.py`; si falta, añádelo allí como par `(claro, oscuro)`.
- **Usa** `theme.hairline(...)` para toda línea de 1 px; fija también `bg_color` si dibujas un marco de 1 px por tu cuenta.
- **Usa** `theme.dot(...)` para todo indicador de estado y acompáñalo siempre de un texto que diga lo mismo.
- **Declara** el origen de toda respuesta nueva con uno de los cuatro textos de la tabla de orígenes; un origen nuevo se añade en `_origin` de `entries.py`.
- **Construye** cada columna de una tabla como una sola etiqueta multilínea con la misma fuente, y mide el ancho de las columnas de código y de valor sobre todas las filas.
- **Implementa** `set_measure` en todo widget que viva dentro del expediente, para que respete la columna de lectura de 420 a 700 px.
- **Usa** el radio de 8 px (`theme.RADIUS`) en superficies y controles, y `RADIUS - 2` solo para lo anidado dentro de otro control.
- **Comprueba** cada widget nuevo en modo claro y en modo oscuro, a 1080 x 760 y a 900 x 640.
- **Deja** a la vista el siguiente paso tras cada asiento con botones de siguiente paso, no con texto.

### Don't:
- **No** uses el azul de acento como fondo del mensaje de la persona, de un título o de un adorno.
- **No** uses `status-ok` ni `status-off` sin un estado real detrás.
- **No** pongas un `CTkFrame` de 1 px sin `bg_color`: no se dibuja.
- **No** uses caracteres de texto como icono o como punto de estado.
- **No** construyas una tabla con una etiqueta por celda ni con fuentes distintas por columna: las filas se desalinean.
- **No** nombres un atributo de una subclase igual que un atributo interno de tkinter o CustomTkinter (por ejemplo `_options`): rompe el widget sin aviso.
- **No** añadas sombras, degradados, transparencias ni un segundo acento.
- **No** añadas un tamaño de letra fuera de 11, 12, 13, 15, 17 y 19 px ni una segunda familia tipográfica.
- **No** colapses ni ocultes la franja institucional; el mínimo de ventana es 900 x 640 px.
- **No** toques widgets desde el hilo que calcula la respuesta; el resultado vuelve por la cola y se pinta en el hilo de la interfaz.
- **No** cambies el escudo, la mascota, el azul institucional ni el nombre «IngeChat 360°».
