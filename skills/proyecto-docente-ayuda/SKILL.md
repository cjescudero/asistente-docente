---
name: proyecto-docente-ayuda
description: "Resolver dudas sobre Asistente docente y el proyecto como ayuda inline. Invocar siempre ante preguntas sobre qué puede hacer el plugin, cómo continuar, siguientes pasos, flujos, archivos, resultados o entradas necesarias, también durante otra skill y al orientar tras una tarea. Revisar primero el contexto disponible de la conversación y el estado pertinente del curso. Responder a la duda o proponer opciones sin iniciar otros procesos. Las preguntas disciplinares sobre contenidos corresponden a mapa-docente-consulta. Answer inline questions about this plugin, course files, available actions and next steps based on the conversation and course state. E.g. “What can I do next?”"
---

# Proyecto docente: ayuda

Follow the [language settings](../../docs/LANGUAGES.md) for this task. Example request: **“What can I do next?”**

Dar una ayuda breve y adaptada al curso. El profesor no necesita conocer nombres
de skills ni leer manuales. Consultar el [catálogo](../../docs/CATALOGO.md) para
enrutar un encargo, y el [contrato del curso](../../docs/PROYECTO-DOCENTE.md) para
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

Para dudas de herramientas o instalación, consultar el [diagnóstico de inicio](../../docs/INSTALACION.md#comprobación-de-herramientas-al-iniciar). Reutilizar las comprobaciones disponibles. Si pide preparar lo que falta, continuar con la [skill de preparación](../proyecto-docente-inicializacion-adaptacion/SKILL.md) solo en su apartado de herramientas, sin reinicializar el curso.

## Reconocer el estado sin leerlo todo

1. Identificar la raíz y leer las instrucciones aplicables. Consultar
   la asignación de espacios en `AGENTS.md` y, cuando exista, la configuración en `{carpeta de gestión}/proyecto-docente.json`. Si no se conoce la raíz, preguntar por ella
   solo si hace falta para resolver esa duda. Ofrecer lo que pueda contestarse
   con la conversación y documentación disponible; no bloquear una explicación
   de formatos por desconocer la carpeta. No confundir la instalación del plugin
   o su repositorio de desarrollo con la raíz de un curso.
2. Revisar solo los índices y registros necesarios: índice del mapa registrado,
   catálogo en `Material generado por IA/bancos/_datos_internos/`, registros `_datos_internos/material-docente.json` y actividades,
   manifiestos de cuestionarios y nombres de lotes en `Entregas/`. Leer cabeceras o informes de ejecución solo
   cuando hagan falta para verificar un indicio. No leer entregas ni calificaciones
   para dar una orientación inicial. La mera presencia de archivos no demuestra
   que estén revisados, actualizados, accesibles o completos.
3. Distinguir lo comprobado, lo pendiente y lo desconocido. Respetar la selección
   y las exclusiones, también mediante enlaces. No ampliar el corpus ni escanear
   todo el curso para suplir información ausente.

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
| Curso sin preparar | «Inicia mi proyecto docente». Se elegirán raíz, fuentes y exclusiones, respetando archivos e instrucciones. |
| El profesor pregunta dónde guardar sus ideas | Consultar la asignación del espacio de notas. Si existe, indicar su ruta. Si falta, sugerir «Añade Notas del curso» o «Usa mi carpeta Cuaderno docente para mis borradores». Las notas son editables por el profesor y quedan fuera del mapa y de las vistas del alumnado. |
| El profesor quiere ordenar ideas | Proponer una agrupación por asunto o por uso, por ejemplo ideas de clase, ideas de cuestionario y planificación. Ofrecerla en la conversación. Crear carpetas, mover notas o incorporar una nota como referencia requiere el encargo correspondiente. |
| Sin mapa comprobado | Recomendar «Crea el mapa docente con estas fuentes». Si la selección está pendiente, proponer todo el material docente admisible de las raíces acordadas y explicar que excluir fuentes puede reducir la cobertura y ralentizar las búsquedas. Preguntar por las raíces si se desconocen. No crear el mapa al orientar. |
| Con mapa | «Consulta el mapa para localizar materiales de este tema», «Muéstrame el mapa» o «Actualízalo con estas fuentes autorizadas». Un índice existente no acredita que sus fuentes estén al día. |
| Con materiales | «Diseñemos una actividad para evaluar estos conocimientos» o «Crea bancos vinculados a estos materiales». Preguntar solo por objetivos, contexto o antecedentes que falten. |
| Con bancos validados | «Prepara modelos de cuestionario sobre estos temas». Por defecto serán cuatro, salvo una cantidad ya indicada. Se necesitan título, cobertura, cantidades, tipos y dificultad; revisar la procedencia antes de prometer equilibrio. |
| Con actividad y sin entregas | Ofrecer «Prepara la carpeta para recibir las entregas de esta actividad». Explicar `Entregas/<actividad>/<convocatoria>/`, trabajos en `recibidos/entregas/`, CSV Moodle en `recibidos/` y salidas en `correccion/`. Si la recepción ya existe, mostrarla y sus entradas pendientes, sin recrearla. |
| Con lote identificado | «Evalúa este lote con los criterios de la actividad». Requiere enunciado y entregables, rúbrica o criterios suficientes, entregas e identificación explícita. Para devolver notas, también una hoja Moodle y sus columnas. |
| Modelos impresos y GIFT disponibles | Ofrecer «Guíame para crear un cuestionario por modelo en Moodle». Derivar a [modelos](../cuestionarios-modelos-imprimir-evaluar/SKILL.md) para comprobar las referencias y la vista del alumnado. |
| Cuestionario realizado o comentarios preparados | Ofrecer una guía para que el profesor descargue el detalle o revise y devuelva los comentarios mediante [observaciones](../cuestionarios-observaciones-calificaciones-alumnado/SKILL.md). En ambos recorridos el profesor opera Moodle. Explicar un paso y esperar su confirmación sin ofrecer ejecutar acciones por él. |
| Con detalle de resultados comprobado | «Añade feedback a estas calificaciones». Requiere detalle por pregunta, manifiesto y hoja Moodle. Una nota global no permite deducir dificultades conceptuales. |

Si ya hay una salida válida para el mismo objetivo y versión, ofrecer usarla,
revisarla o actualizarla. Ante un indicio incompleto, verificar el registro o
índice mínimo antes de afirmar que el proceso se ha realizado; un directorio o
nombre «final» no lo demuestra. No pedir de nuevo datos o decisiones conocidos.

Las tareas con adjuntos suficientes pueden comenzar aunque el curso no tenga
mapa; recomendarlo no lo convierte en requisito universal. Si el profesor ha
elegido expresamente trabajar sin fuentes, respetarlo y ofrecer tareas con
adjuntos, sin insistir en la creación del mapa.

Presentar también, cuando sean pertinentes, los apoyos de redacción y estudio:
**infografías y diapositivas visuales individuales**, **apuntes de estudio** y
**redacción en español conciso o en inglés técnico claro a petición del docente**. Si quiere combinar dos skills,
mostrar una petición como «Crea la wiki en español simplificado». No prometer presentaciones editables,
certificación del estándar ni imágenes o PDF cuando falten esas capacidades.

## Límites y continuidad

Esta orientación es de solo lectura y no requiere otra autorización para
consultarse ante una duda. Resolverla y retomar el flujo en curso si lo había;
una interrupción para pedir ayuda no cancela el encargo ni autoriza ampliarlo.

La orientación no cambia archivos, notas, selección de fuentes ni permisos y no
crea mapas, bancos o actividades. Esperar a que el profesor elija o formule un
encargo. Si ya lo ha hecho, pasar a la skill correspondiente sin pedir una
confirmación redundante. Reutilizar sus respuestas en el diálogo posterior.

Explicar solo los límites que afecten a la opción elegida: rúbrica completa y
soluciones reservadas al docente; evaluación basada en evidencias; [acompañamiento en Moodle](../../docs/MOODLE.md#acompañamiento-en-moodle) para cuestionarios; notas del cuestionario conservadas al añadir feedback.
Los nombres `docente/` y `alumnado/` organizan contenidos, no controlan accesos.

## Sugerir el siguiente paso

Cuando la respuesta requiera continuidad, aplicar el
[cierre contextual de los flujos](../../docs/FLUJOS-DOCENTES.md) directamente,
sin volver a invocar esta skill. Terminar con la respuesta a la duda y, cuando
procedan, de una a tres opciones sustentadas y sus entradas pendientes. No
repetir un menú completo ni convertir una sugerencia en ejecución.

En cursos con carpetas numeradas, consultar los espacios y la selección del JSON. Localizar la carpeta de gestión existente como `Archivos de gestión del proyecto/` o `Gestión del proyecto/`, también cuando esté oculta en Finder.

En cursos portables aplica la [convención de nombres](../../docs/PORTABLE.md) a las nuevas rutas descriptivas y consulta los espacios configurados. Conserva los originales y los nombres técnicos obligatorios. Para calificaciones sigue la [organización por modalidad](../../docs/ASSESSMENTS.md).
In portable courses use [portable names](../../docs/PORTABLE.md) for new descriptive paths, preserve originals and required technical names, and follow the [assessment layout](../../docs/ASSESSMENTS.md) for grades.


Si se consultó contenido del mapa, el agente principal aplica al cierre la [mejora continua](../../docs/MAPA-DOCENTE.md#mejora-continua) según la modalidad del curso. No repetirla al orientar, mantener el mapa o mostrar vistas.
