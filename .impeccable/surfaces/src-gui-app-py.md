---
version: 1
slug: "src-gui-app-py"
primary_target: "src/gui/app.py"
related_targets: []
---

# Ventana de chat (src/gui)

Alcance: la única ventana de la aplicación de escritorio. Modo: Operate. Usuario: aspirantes y estudiantes en su propia PC, sesiones cortas, una duda concreta por visita. Plataforma: CustomTkinter (sin sombras, desenfoque, degradados ni opacidad; etiquetas de texto plano). Construcción code-led: no hay generación de imágenes en la sesión.

## Direction contract

THESIS: IngeChat se lee como el expediente académico oficial de la UNEFA, no como una app de mensajería. Rechaza el arreglo por defecto de cabecera azul, burbujas redondeadas y chips en píldora.

OWN-WORLD: franja lateral azul marino institucional con el escudo; papel frío casi blanco; líneas finas de 1 px en lugar de sombras; un solo radio de 8 px; azul UNEFA como único acento, reservado a acciones, selección y estado; cifras y códigos de asignatura en columnas fijas.

STORY: la persona ve las cuatro carreras siempre a mano, elige una y recibe un asiento de documento con su origen declarado (datos de la sede o IA); el pensum llega como tabla real por semestre con código, asignatura y UC; cada asiento deja a la vista el siguiente paso.

FIRST VIEWPORT: columna izquierda fija de 236 px con escudo, nombre, índice de carreras, estado de la IA, modo oscuro y nueva conversación. A la derecha, franja de contexto con la carrera activa, el expediente de la conversación y abajo el campo de escritura con el botón de enviar, que es la acción principal.

FORM: «Expediente académico (récord oficial de notas)», candidato 6 de 7 de la lista propia; seed key ab3c3732. Aportes de los retadores declinados: de la consola grafito, paneles persistentes separados por costuras de 1 px; del tablero de salidas, columnas que nunca se mueven y cifras tabulares; del catálogo de evento, el código como dato de primera clase.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
