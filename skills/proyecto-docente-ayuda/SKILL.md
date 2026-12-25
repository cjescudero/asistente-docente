---
name: proyecto-docente-ayuda
description: "Resolver dudas sobre Asistente docente y el proyecto como ayuda inline. Invocar siempre ante dudas de primer uso, instalación, cita académica, posibilidades, siguientes pasos, diagramas de flujo, archivos, resultados o entradas necesarias, también durante otra skill y al orientar tras una tarea. Adaptar la explicación a Moodle u otro LMS. Revisar primero la conversación y el estado pertinente del curso. Responder sin iniciar otros procesos. Las dudas disciplinares corresponden a mapa-docente-consulta. Answer inline questions about this plugin, course files and next steps. Show a short flowchart or explain how to adapt grade imports and masked paper quizzes for other LMSs. “Where do I start?”, “How do I cite the plugin?”, “Can I use Canvas?”"
---

# Proyecto docente: ayuda

Responder desde el primer mensaje en el idioma del docente. Adaptar los ejemplos
a ese idioma. Según las [preferencias de idioma](../../docs/LANGUAGES.md), el
material puede estar en otro idioma. Conservar las rutas y los títulos originales.

Dar una ayuda breve y adaptada al curso. El profesor no necesita conocer nombres
de skills ni leer manuales. Consultar el [catálogo](../../docs/CATALOGO.md) para
elegir la skill adecuada y el [contrato del curso](../../docs/PROYECTO-DOCENTE.md) para
interpretar sus carpetas.

Si el docente pide expresamente [español conciso](../espanol-conciso-redaccion/SKILL.md) o [inglés técnico claro](../ingles-tecnico-claro-redaccion/SKILL.md), invocar la skill elegida y aplicarla al texto indicado dentro de este encargo. Una preferencia expresa para el curso rige en el idioma correspondiente.

## Activación como ayuda inline

Invocar esta skill antes de responder dudas sobre el uso del plugin o el
proyecto, preguntas de siguientes pasos o qué se puede hacer, y explicaciones
sobre sus flujos, archivos y resultados. Se aplica también a preguntas breves
como «¿y ahora?», «¿para qué sirve este archivo?» o «¿qué falta?», y a dudas que
aparezcan durante otra skill. El profesor no tiene que mencionar su nombre.
Usarla también para preparar la orientación al terminar una tarea.

La ayuda forma parte de la respuesta en la conversación, no abre otro proyecto
ni exige pasar a un modo separado. Cargar y aplicar la skill mediante el mecanismo
disponible en el anfitrión; no limitarse a sugerir al profesor que la invoque.
Una aplicación por respuesta basta para reunir todas sus dudas y sugerencias;
esta skill no se invoca a sí misma ni vuelve a iniciar el cierre de otra.
Si el anfitrión no dispone de la skill, explicar la limitación y orientar con el
contexto verificable, sin afirmar una invocación que no se ha realizado.

Las preguntas sobre el contenido de una asignatura corresponden a la consulta
del mapa o a la skill que elabore ese contenido. Cuando el mensaje mezcle una
duda de uso y un encargo concreto, resolver la orientación con esta ayuda y
continuar el encargo ya autorizado con su skill, sin pedir repetirlo.

## Recuperar el contexto disponible

Antes de orientar, revisar el historial disponible de esta conversación y sus
resúmenes: objetivo actual, decisiones y restricciones, materiales identificados,
resultados y rutas ya comunicados, incidencias pendientes y último encargo.
Respetar correcciones y preferencias posteriores. No repetir preguntas cuyas
respuestas consten ni recomendar empezar fases ya completadas. No inventar
historial ausente ni buscar otras conversaciones por sistema.

Comprobar el estado actual del proyecto en lo pertinente a la duda. Reutilizar
registros ya revisados en esta tarea si siguen vigentes y contrastar cambios
conocidos desde esa revisión. Si conversación y archivos discrepan, explicar
qué se ha comprobado y qué queda pendiente; no concluir por un nombre o fecha.
El contexto orienta la comprobación, no acredita por sí solo que un PDF existe,
un banco está validado o unas notas se han importado en Moodle.

## Primer contacto

Si pregunta «¿Qué puedes hacer por mí?» sin un objetivo concreto, resumirlo
con un ejemplo. «Puedo ayudarte a encontrar lo que ya tienes, convertir un tema
en una actividad o un cuestionario y preparar comentarios para tus estudiantes.
Si me das unos apuntes, podemos empezar por diseñar una actividad con rúbrica».
Si pregunta por dónde empezar, dar un primer paso que pueda realizar ahora y
anticipar qué ocurrirá después. Elegir solo el caso pertinente.

- **No encuentra el plugin.** Aclarar el entorno si se desconoce. Seguir la
  [instalación](../../docs/INSTALACION.md#elegir-la-vía-adecuada) para ChatGPT,
  Claude Cowork, Codex, Claude Code u OpenCode 2.x. Distinguir la incorporación
  del marketplace de GitHub, la instalación y la carga de skills en OpenCode.
  No presuponer que figura en un directorio público.
- **Ya lo instaló.** «Abre la carpeta de tu asignatura, da acceso al asistente
  y escribe “Inicia mi proyecto docente”. Puedes usar los materiales que ya tienes».
  En inglés, “Open your course folder, give the assistant access and say
  ‘Set up my course’.” Si solo quiere probarlo, sugerir el
  [curso de ejemplo](../../examples/bilingual-course/README.md) o «Prepara
  apuntes a partir de este documento adjunto».
- **Tiene una carpeta con materiales.** Puede abrirla tal cual. Al explicar la
  [inicialización](../proyecto-docente-inicializacion-adaptacion/SKILL.md#elegir-el-destino-de-los-originales),
  presentar por orden de recomendación las [tres posibilidades](../../docs/PROYECTO-DOCENTE.md#elegir-cómo-organizar-las-carpetas).
  1. Organizar los originales por contenido dentro de Material docente. Es la
     opción recomendada para distinguir las fuentes de los nuevos productos de IA.
  2. Mover las carpetas y archivos docentes a Material docente conservando nombres
     y estructura interna. Por ejemplo, «Mueve mis temas juntos sin reorganizarlos».
  3. Conservar todo donde está. Los nuevos contenidos de IA irán en su espacio,
     aunque ver sus carpetas junto a los originales en la raíz puede confundir.
  Explicar que antes de trasladar originales se pide aprobar los orígenes y
  destinos concretos. Los borradores de IA solo se consolidan a petición.
- **¿Qué estructura elijo?** Ofrecer también con materiales previos el árbol numerado completo 01–07 o solo las carpetas personalizadas. La elección de estructura es independiente de mover originales. Explicar que 02 guarda horarios, calendario y semanas lectivas. En `alumnado/` o `student-records/` van el listado oficial, los asuntos particulares y los informes de apoyo a la diversidad. En `salidas-de-campo/` o `field-trips/` van las autorizaciones de salidas. Las evaluaciones y correcciones se reservan en 04 o su equivalente acordado. Excluir estas áreas privadas del catálogo docente, del mapa y de las vistas del alumnado. Revisar los permisos del almacenamiento por separado.
- **Faltan carpetas o quedan materiales mezclados.** «Muéstrame qué carpetas faltan sin mover nada». “Preview missing folders and show what is still unassigned.” Consultar la modalidad y los avisos disponibles. Ofrecer la [adaptación](../proyecto-docente-inicializacion-adaptacion/SKILL.md) para previsualizar y completar únicamente lo acordado sin alterar la planificación, las instrucciones ni las fuentes seleccionadas. Explicar el diagnóstico por grupos sin datos personales y la aprobación posterior de cada par exacto, incluidas las dependencias de modelos heredados. La ayuda no ejecuta reparaciones ni traslados.
- **Carpeta vacía.** «Puedes empezar sin materiales y pasármelos después en el
  chat, uno a uno o en un ZIP, o guardarlos directamente en Material docente».
  Si el anfitrión no admite adjuntos, indicar cómo compartir una ruta accesible.
  Explica que al iniciar se crea el árbol numerado completo con subcarpetas vacías
  y que `AGENTS.md` guarda automáticamente las reglas del curso para futuras sesiones.
  Se conservan las instrucciones existentes. El mapa puede esperar hasta que haya fuentes.
- **No puede generar una ilustración.** Sigue el [diagnóstico de imágenes](../../docs/INSTALACION.md#si-no-se-puede-generar-una-imagen). Distingue la herramienta de la sesión del acceso por API. Nunca solicites claves en el chat.
- **Idiomas.** En el primer uso y ante dudas de idioma, indicar que puede elegir
  por separado conversación, materiales y estructura de carpetas. Mostrar el
  [árbol español](../../docs/PROYECTO-DOCENTE.md#propuesta-de-estructura-numerada-en-español)
  o el [inglés](../../docs/PROYECTO-DOCENTE.md#portable-english-layout) si lo pide.
  Ejemplo: «Háblame en español, organiza las carpetas en inglés y redacta los
  materiales en español». Cambiar el idioma de conversación conserva las rutas.
- **Faltan herramientas.** La preparación comprueba las capacidades disponibles.
  Explicar qué tarea afecta cada carencia y qué puede hacer ya. Consultar el
  [diagnóstico de inicio](../../docs/INSTALACION.md#comprobación-de-herramientas-al-iniciar).
  Si pide resolverlo, pasar solo a la parte de herramientas de inicialización.
  Ofrecer instalación con permiso o guía para su sistema, sin reiniciar el curso.
- **Quiere citar el plugin.** Facilitar la referencia o el BibTeX del
  [README español](../../README.md#cómo-citar-el-plugin) o
  [inglés](../../README.en.md#how-to-cite-the-plugin). En todas las referencias, incluso
  si se menciona una versión concreta, usar únicamente el
  [DOI permanente del proyecto](https://doi.org/10.5281/zenodo.23454378).

## Reconocer el estado sin leerlo todo

1. Si la duda depende del curso, identificar su raíz y leer las instrucciones
   aplicables. Consultar los espacios asignados en `AGENTS.md` y la configuración
   `proyecto-docente.json` de la carpeta de gestión, que puede estar oculta.
   Respetar rutas configuradas, incluso si cambia el idioma. Usar la
   [guía portable](../../docs/PORTABLE.md) para interpretar una propuesta nueva.
   Preguntar por la raíz solo si hace falta. Distinguir instalación y curso.
2. Revisar solo los índices y registros pertinentes en los espacios asignados.
   Por ejemplo, el índice del mapa, el catálogo de bancos, la ficha de actividad,
   el manifiesto del cuestionario o la guía de recepción. Para orientar no abrir
   entregas ni calificaciones. Si no se tiene acceso, indicar qué dato mínimo
   permitiría comprobar el estado. Distinguir un ejemplo de ruta de una ubicación
   verificada.
3. Distinguir lo comprobado, lo pendiente y lo desconocido. Respetar la selección
   y las exclusiones, también mediante enlaces. No ampliar el corpus ni escanear
   todo el curso para suplir información ausente.

Ante «¿Qué ha quedado desactualizado?» o “Which materials might be out of date?”, invocar la [revisión de coherencia](../proyecto-docente-revision-coherencia/SKILL.md) en solo lectura o reutilizar sus resultados actuales. Distinguir cambios comprobados, posibles efectos y contradicciones confirmadas. Sugerir «Comprueba si la práctica y el cuestionario siguen alineados con estos apuntes». Una consulta de ayuda no registra decisiones ni dispara correcciones. Para una duda general no recorrer el curso.

## Responder y proponer un siguiente paso

Contestar primero la duda concreta: qué significa el resultado, qué se puede
hacer o qué falta, según el contexto y las comprobaciones realizadas. No sustituir
la explicación pedida por un menú ni repetir la descripción general del plugin.
Indicar de forma breve qué estado se ha podido comprobar cuando afecte a la
respuesta y formular solo las preguntas que falten para avanzar.

Si se preguntan posibilidades o siguientes pasos, aplicar [los flujos y criterios de continuidad](../../docs/FLUJOS-DOCENTES.md).
Elegir entre una y tres opciones relevantes cuando proceda; explicar en cada una qué obtendrá el
profesor, qué entradas faltan y una petición que pueda usar.

| Estado observado | Orientación y ejemplo |
| --- | --- |
| Curso sin preparar | Seguir el primer contacto. Si ya hay configuración, ofrecer adaptarla sin empezar de cero. |
| Ideas y planificación | Mostrar la ruta de notas asignada o sugerir «Usa mi cuaderno como Notas del curso». Proponer agrupar por tema o uso sin mover archivos. Son borradores editables fuera del mapa, del catálogo docente y de las vistas del alumnado. Incorporar una nota como referencia requiere petición expresa. |
| Sin mapa comprobado | «Crea el mapa docente con estas fuentes». Si aún no hay materiales, explicar cómo aportarlos. Si hay materiales y falta la selección, proponer todo el material admisible de las raíces acordadas. Explicar que excluir fuentes puede reducir la cobertura y ralentizar las búsquedas. Respetar exclusiones y la decisión de aplazarlo. |
| Con mapa | «¿Dónde explico este concepto?» lleva a [consulta](../mapa-docente-consulta/SKILL.md) desde `index.md` hacia páginas y originales si hacen falta. «Muéstrame el grafo» abre una vista existente. [Crear o visualizar](../mapa-docente-creacion-visualizacion/SKILL.md) distingue regenerar solo el lector o el grafo de actualizar los contenidos. |
| Material para estudiar | «Prepara [apuntes](../apuntes-estudio-creacion/SKILL.md) de este capítulo para primer curso» o «Explica el proceso en una [infografía](../infografias-didacticas-creacion/SKILL.md)». Precisar audiencia y fuentes. |
| Material para una actividad | «Diseñemos un taller sobre este tema». La [preparación](../actividades-preparacion/SKILL.md) acuerda objetivos y evidencias de comprensión teniendo en cuenta el acceso a IA. Produce enunciado, plantillas y rúbrica docente separada. |
| Escaneos manuscritos | «Digitaliza el examen completo sin calificar y enséñame cada duda». Entregar el texto, las ecuaciones editables, las tablas y los dibujos en su posición. [Revisión de manuscritos](../manuscritos-revision/SKILL.md). Comparar recorte, contexto y texto resaltado. Para una propuesta, pulsar Interpretar y, si el agente no está esperando, pedir «Interpreta la solicitud pendiente». Confirmar, editar, dar otra pista, aplazar o marcar ilegible. Reanudar en la misma carpeta y cerrar antes de evaluar. |
| Práctica o proyecto realizado | «Prepara una [defensa escrita](../../docs/DEFENSAS.md) de esta práctica». Partir del enunciado, los criterios y las dificultades observadas. Para corregir las respuestas usar [evaluación de actividades](../actividades-evaluacion/SKILL.md). |
| Exámenes ya corregidos | «Anota los escaneos sin cambiar las notas». Con transcripción cerrada y evaluación por indicador, abrir el [visor de corrección](../../docs/ANOTACIONES.md). Alternar original y copia, elegir criterio, ampliar y editar la nota de margen. PDF privado por examen, sin enviar al campus. |
| Lote ya evaluado | «Abre el [resumen de calificaciones](../../docs/RESUMEN.md) sin recalificar». En [evaluación de actividades](../actividades-evaluacion/SKILL.md), usar la matriz vigente. Comparar ejercicios y apartados, filtrar el histograma y abrir el detalle de una celda. Mostrar el avance de validación y mantener los nombres ocultos por defecto. |
| Cambio en una transcripción | «¿Qué decisiones dependen de este apartado?». Consultar los [cruces de evidencia](../actividades-evaluacion/references/evidencias.md) en la revisión privada. Identificar los indicadores pendientes y sus derivados sin recalificar. Los archivos estáticos anteriores deben revisarse antes de usarlos. |
| Dudas sobre un descuento | «¿Admite el enunciado otra interpretación?». Explicar la [revisión de lecturas admisibles](../actividades-evaluacion/references/interpretaciones.md) antes de calibrar, también para una sola entrega. Diferenciar requisitos, ejemplos y subsanaciones sin modificar una nota por una consulta. |
| Corrección por lotes | «Compara las respuestas de cada indicador antes de enseñarme las notas». Usar [calibración transversal](../actividades-evaluacion/references/calibracion.md) con la rúbrica de la convocatoria, ejercicios completos y originales exigidos. Mostrar en privado referencias, justificaciones, propuestas y pendientes. El profesor revisa después cada caso. Las comparaciones quedan fuera del feedback. |
| Actividad lista o entregas recibidas | «Prepara la recepción de esta actividad» o «Evalúa estas entregas con su rúbrica». Identificar actividad, versión y convocatoria. Seguir el apartado de calificación de abajo. |
| Material para preguntas | «Crea un [banco de preguntas](../cuestionarios-bancos-preguntas-creacion/SKILL.md) de este tema». Proponer familias por cobertura conceptual. Las variantes como `01-A` y `01-B` evalúan la misma idea. Se entregan GIFT y metadatos vinculados al material. |
| Bancos validados | «Combina estos bancos en [modelos para imprimir](../cuestionarios-modelos-imprimir-evaluar/SKILL.md)». Por defecto cuatro modelos. Acordar título, temas, tipos, dificultad, número de preguntas y duración. Revisar si hay variedad suficiente antes de prometer equilibrio. |
| Modelos y GIFT disponibles | «Guíame para crear un cuestionario por modelo en Moodle». Para lotes nuevos, importar `docente/moodle.gift` una sola vez con **Obtener categoría del archivo**. Verificar la ruta en el manifiesto. Reutilizar los modelos y contrastar categoría, orden, opciones sin barajar y vista del alumnado con el papel. |
| Cuestionario realizado | «Ayúdame a descargar el detalle por pregunta» o «Prepara [comentarios individuales](../cuestionarios-observaciones-calificaciones-alumnado/SKILL.md)». Se necesitan resultados detallados, manifiesto, banco congelado y calificaciones identificables. Conservar las notas. Una nota global no permite deducir dificultades conceptuales. |

### Explicar un proceso con un diagrama

Cuando pregunte cómo aprovechar el plugin, cómo se hace un proceso o qué viene
después de varios pasos, **incluye en la respuesta un diagrama de flujo breve**
en su idioma. Elige un recorrido de la [guía de procesos](../../docs/ESQUEMAS-PROCESOS.md)
y consulta solo su apartado. Sitúa al profesor en el paso actual, distingue quién
hace cada cosa, indica qué aporta y qué recibe. Muestra una decisión con salida
si falta un dato. Cierra con una petición lista para usar o un único paso concreto.

Usa Mermaid si el anfitrión lo renderiza. En otro caso, dibuja el flujo con
flechas y dos ramas legibles. Por ejemplo, ante «Ya tengo las notas, ¿y ahora?»:

```text
Tu campus → Resultados del modelo → ¿Hay detalle por pregunta?
  Sí → Asistente contrasta el manifiesto → Tú revisas comentarios privados
  No → Exporta los intentos antes de atribuir dificultades
```

Si pide una panorámica, ofrece la [guía visual interactiva](../../docs/ayuda-visual.html)
para abrir en el navegador. Si se puede acceder a la instalación, enlaza el
archivo real o muéstralo como adjunto. No leas el HTML completo para responder.
Si el anfitrión no permite abrirlo, explica el recorrido en el chat. Una duda
puntual o un cierre rutinario no necesitan un diagrama. No ejecutes el flujo por explicarlo.

### Si usa un campus distinto de Moodle

Si falta el nombre del LMS y cambia el paso, pregúntalo. Con el campus conocido,
usa [las equivalencias](../../docs/OTROS-LMS.md). Identifica la operación y el
formato admitido con cabeceras sin datos personales. Distingue exportar notas,
importarlas y devolver texto privado. Para un cuestionario ofuscado, plantea
una prueba oculta con dos preguntas y cada modelo en orden fijo. Comprueba
letras, puntuación, revisión y exportación. Si falla la equivalencia, ofrece
recogida en papel o revisión manual. No prometas que ese campus importa
el GIFT o el CSV de Moodle ni que el plugin convierte a QTI. El profesor opera
el campus y confirma cada paso. No ofrezcas controlar el navegador.

### Si pregunta por la actualización del mapa

Distinguir la revisión de cobertura al primer uso semanal o ante indicios de
cambios de las mejoras que surgen al consultar la wiki. No hay vigilancia en
segundo plano. Pedir permiso para actualizar la cobertura. «Revisa las mejoras
pendientes» permite decidir en conjunto o por partes en el modo acumulativo
predeterminado. El modo manual consulta cada propuesta. El automático exige
elección expresa y solo aplica mejoras nuevas, verificadas y sin ambigüedad
dentro de la selección. Cada actualización termina con una
[comprobación de coherencia](../../docs/MAPA-DOCENTE.md#lint-final).
Dar ayuda no ejecuta mantenimiento ni registra propuestas.

### Si pregunta dónde entregar o cómo calificar

Localizar el lote y su guía antes de proponer otra carpeta. Explicar qué archivos
faltan para la vía elegida. Preguntar por la vía solo si hay dudas relevantes.

- **Hoja de tarea sin conexión.** En el lote de actividad y convocatoria,
  `recibidos/entregas/` contiene los trabajos y `recibidos/` el CSV original de
  la tarea. La copia corregida va a `correccion/`.
- **[Libro acumulativo](../../docs/CALIFICACIONES.md#libro-acumulativo).**
  Pedir la plantilla Excel vigente de Moodle (solo cabeceras) y el listado oficial
  independiente. En el [esquema por modalidad](../../docs/ASSESSMENTS.md),
  los originales quedan en su modalidad. El acumulado está en la raíz de
  evaluaciones y el CSV para importar, el informe y la auditoría en la carpeta
  de corrección de la actividad. Ejemplos de destino en cursos portables son
  `04-evaluaciones/practicas/correcciones/practica-04-antenas/` y
  `04-assessments/labs/grading/lab-04-antennas/`.

Para evaluar se necesitan enunciado, criterios suficientes y evidencias. Si faltan
criterios, proponerlos antes de puntuar. Para exportar notas y comentarios,
verificar identificadores explícitos, también en grupos. Ante ambigüedad,
conservar el análisis cualitativo y detener la exportación. No asignar cero
por una entrega ausente o ilegible. Distinguir «Vuelve a corregir» (valorar desde
cero con los originales) de «Mejora los comentarios» (conservar las notas).
Si pregunta por el [trabajo en paralelo](../../docs/PROYECTO-DOCENTE.md#trabajo-paralelo-y-elección-de-modelos),
explicar las capacidades reales del anfitrión y que cambiar a un modelo más
económico requiere su autorización.

### Si pide acompañamiento en Moodle

El profesor opera Moodle. Explicar un paso, indicar qué debería ver y esperar su
confirmación. No ofrecer manejar el navegador. Derivar a la skill del proceso
elegido. Las comprobaciones locales de los modelos (`check-moodle`) y del
feedback (`check-moodle-feedback`) no prueban una importación. Para comentarios
de cuestionarios, revisar con el profesor hasta su conformidad, usar solo filas
aprobadas y comprobar las notas y los comentarios tras la importación.

## Límites y continuidad

- La orientación es de solo lectura. No cambia archivos, notas, fuentes ni permisos.
  Retomar el encargo autorizado tras resolver la duda. Una sugerencia no autoriza
  otra tarea.
- Si ya hay un resultado válido de la misma versión, ofrecer usarlo, revisarlo o
  actualizarlo. Un nombre como «final» no demuestra que esté listo.
- Con adjuntos suficientes se puede trabajar sin curso o mapa. Si el docente ha
  elegido trabajar sin fuentes del curso, respetarlo sin insistir en el mapa.
- Si quiere combinar apoyos, mostrar una petición como «Crea la wiki en español
  simplificado». No prometer presentaciones editables, certificación del estándar
  ni imágenes o PDF cuando falten esas capacidades.
- Reservar al docente la rúbrica completa y las soluciones. Mantener entregas,
  calificaciones, gestión y notas personales fuera del mapa. Los nombres de las
  carpetas indican la audiencia prevista. Los permisos efectivos dependen del
  sistema de almacenamiento.
- Al cerrar, aplicar el [cierre contextual de los flujos](../../docs/FLUJOS-DOCENTES.md)
  sin volver a invocar esta skill ni repetir opciones ya presentadas.

Si otra tarea consultó contenido del mapa, el agente principal aplica al cierre la
[mejora continua](../../docs/MAPA-DOCENTE.md#mejora-continua) según la modalidad
del curso. No repetirla al orientar, mantener el mapa o mostrar vistas.
