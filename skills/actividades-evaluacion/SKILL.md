---
name: actividades-evaluacion
description: "Corregir defensas escritas, exámenes abiertos, trabajos, informes o notebooks con su enunciado y rúbrica. Buscar evidencias entre ejercicios y revalidar valoraciones si cambia una transcripción. Revisar lecturas admisibles y calibrar por indicador. Anotar escaneos y abrir el resumen privado sin recalificar. Justificar notas y preparar feedback en CSV para Moodle. No usar para crear materiales, procesar cuestionarios ofuscados ni atribuir uso de IA sin pruebas. Grade written defenses and submissions against the brief and rubric. Check related evidence, changed transcripts and reasonable readings before deductions. Calibrate batches by indicator, annotate scans, show a private grade overview without regrading and prepare individual Moodle feedback. E.g. “Grade these submissions.”"
---

# Actividades: evaluación

Follow the [language settings](../../docs/LANGUAGES.md) for this task. Example request: **“Grade these submissions.”**

Aplicar los criterios del profesor a evidencias de cada entrega. No deducir una política de evaluación ni una sanción a partir del estilo del texto o de una respuesta inesperada.

Si el destino es [otro LMS](../../docs/OTROS-LMS.md#devolver-notas-y-comentarios), adaptar la explicación con la ayuda del proyecto. Contrastar la plantilla propia del campus y sus vías de comentarios privados. No presentar el CSV de Moodle como importable en otra plataforma.

Si el docente pide expresamente [español conciso](../espanol-conciso-redaccion/SKILL.md) o [inglés técnico claro](../ingles-tecnico-claro-redaccion/SKILL.md), invocar la skill elegida y aplicarla al texto indicado dentro de este encargo. Una preferencia expresa para el curso rige en el idioma correspondiente.

## Contexto del proyecto

Para consultar notas o estadísticas existentes, ir a [Resumen del lote](#resumen-del-lote) y no iniciar una nueva corrección. Para una petición de anotar o revisar marcas de una evaluación existente, ir directamente a [Escaneos anotados](#escaneos-anotados) y verificar la convocatoria sin iniciar una corrección nueva.

Antes de corregir, invocar la [revisión de coherencia](../proyecto-docente-revision-coherencia/SKILL.md) y comprobar la [versión de la convocatoria](../../docs/CONVOCATORIAS.md). Evaluar desde cero con el enunciado y los criterios que regían en esa entrega. Si difieren de los actuales, usar la versión histórica verificada o consultar cuál se aplicó. No incluir entregas ni resultados en el catálogo, las síntesis o el informe de coherencia.

Resolver las rutas desde los espacios asignados del curso. Los nombres de carpeta de los ejemplos corresponden a la configuración inicial. Si hay varias raíces posibles, reutilizar la decisión del encargo o preguntar por el destino. Consultar el catálogo por identidad y versión cuando el trabajo dependa de materiales persistentes.

Aplicar el [contrato común del proyecto](../../docs/PROYECTO-DOCENTE.md) solo en
lo necesario para el encargo: respetar selección y exclusiones, consultar el
índice del mapa existente y comprobar las entradas requeridas. Un texto o
adjuntos suficientes permiten avanzar sin exigir una wiki ni carpetas llenas.
No incorporar entradas de este encargo al corpus automáticamente.

Ante dudas sobre el uso, flujo, archivos o resultados del plugin, o preguntas
sobre siguientes pasos y posibilidades, invocar
[Proyecto docente: ayuda](../proyecto-docente-ayuda/SKILL.md) antes de responder.
Transferirle el objetivo, las decisiones conocidas y los resultados de esta tarea;
tras resolver la duda, retomar el encargo ya autorizado.


En proyectos con `04-evaluaciones/` o `04-assessments/`, seguir [Evaluaciones](../../docs/ASSESSMENTS.md). Mantener la plantilla y el acumulado en esa raíz y los resultados individuales en `<tipo>/correcciones/<actividad>/` o `<type>/grading/<activity>/`. Conservar los originales en la modalidad acordada. In numbered courses use the shared root gradebook for all categories. Keep all results outside the map.

En los demás proyectos `curso-v4`, organizar el lote en `Entregas/<actividad>/<convocatoria>/`,
con el mismo identificador y nombre de carpeta que la actividad. Guardar los
trabajos en `recibidos/entregas/`, la hoja Moodle original en `recibidos/` y las
correspondencias explícitas, cuando sean necesarias, en `recibidos/identificacion/`.
En el esquema anterior, guardar el acumulado en `Correcciones/` del espacio de entregas y cada informe, auditoría y CSV individual en `Correcciones/<actividad>/`. La hoja sin conexión usa `correccion/` del lote. Mantener todo resultado fuera de la wiki.
Reutilizar el lote preparado y su LEEME; si falta, prepararlo dentro del encargo
de evaluación según [Recepción y corrección](../../docs/ACTIVIDADES.md#recepción-y-corrección).
La convocatoria distingue entrega ordinaria, recuperación u otros lotes acordados.
Conservar originales intactos y distinguir entrada de salida. Respetar los destinos explícitos. Todo el lote queda fuera de la wiki;
esa exclusión no impide la evaluación expresamente solicitada.

## Una sola corrección vigente

Ante una nueva corrección, evaluar de cero con los trabajos originales y el material docente vigente. No consultar informes, CSV, notas, comentarios ni auditorías anteriores como evidencia, ni siquiera al repartir el trabajo. Solo después de cerrar la valoración, integrar las otras actividades del acumulado. Preparar y comprobar los nuevos resultados antes de sustituir los derivados de esa actividad. Retirar los derivados obsoletos identificados sin tocar originales, otras actividades ni archivos ajenos. No dejar históricos, comparaciones, nombres numerados o carpetas por fecha salvo petición expresa. Si se pide solo redacción, conservar la valoración vigente y comprobar que no cambia ninguna nota.

## Preparar la evaluación

[Definición, planificación y evaluación / Activity lifecycle](../../docs/ACTIVIDADES.md#definición-planificación-y-evaluación). Contrasta las asignaciones y el orden con la planificación reservada. Conserva las evidencias y fichas cumplimentadas en evaluación. No recalifiques por reorganizar.

Check allocations and order against private planning records. Keep completed forms and evidence in assessment. Reorganisation does not authorise regrading.

Usar el enunciado definitivo y las modificaciones comunicadas por el profesor. Respetar el formato libre cuando se haya acordado. Un plan preliminar, una herramienta opcional o el formato de la solución no añaden requisitos. Leer el enunciado utilizado, la rúbrica, las restricciones y la resolución o guía
disponibles. Si existe `actividad.json`, comprobar su versión y los archivos
asociados conforme al [registro de actividad](../../docs/ACTIVIDADES.md).
Confirmar la identidad mediante identificadores explícitos, sin emparejar personas
por parecido de nombres. Para grupos, requerir la correspondencia grupo–miembros
y la regla docente para repartir la calificación. Examinar solo el lote solicitado.

Si no existe rúbrica suficiente, proponer criterios antes de asignar calificaciones definitivas. Se puede avanzar con un análisis cualitativo explícitamente provisional. Usar la [referencia de evaluación](references/evaluacion.md) para extracción, evidencias y casos ambiguos.

## Escaneos manuscritos

Si hace falta transcribir o hay lecturas dudosas, separar primero la [revisión de manuscritos](../manuscritos-revision/SKILL.md). No enviarle criterios ni soluciones. Retomar la evaluación solicitada tras el cierre explícito, con la transcripción confirmada, sus páginas y dibujos. Contrastar el original autorizado si hace falta. No usar propuestas, pistas ni comentarios privados como respuesta. Dejar los ilegibles pendientes de aclaración sin penalización automática.

## Vigencia de evidencias

En correcciones individuales y por lotes, [comprobar las dependencias](references/evidencias.md) antes de presentar o reutilizar valoraciones, comparaciones, comentarios, anotaciones y exportaciones. Si una transcripción vinculada cambia o desaparece, avisar, retirar de uso los derivados afectados y mantener los indicadores dependientes pendientes. Conservar las decisiones docentes para revalidarlas, sin convertirlas en ceros, recalificar ni extender la incidencia por mera afinidad. Seguir esta comprobación también en consultas sin recalificación.

## Escaneos anotados

Cuando se solicite, aplicar el [procedimiento de anotación privada](../../docs/ANOTACIONES.md) tras cerrar la transcripción y valorar por rúbrica, incluida la calibración del lote si procede. Reutilizar la evaluación vigente y sus ajustes docentes cuando ya existe. No recalificar, aprobar ni modificar el feedback del LMS al anotar.

Verificar cada pasaje y su posición real, también en continuaciones. Reservar las omisiones al margen. Ofrecer el visor de corrección separado de las dudas de transcripción y generar una copia PDF por examen. Revisar de nuevo las marcas y notas afectadas si cambian las fuentes o decisiones. Advertir que el escaneo puede contener datos personales.

## Defensa escrita de prácticas

Al corregir un examen abierto sobre una entrega, aplicar la
[guía de defensas escritas](../../docs/DEFENSAS.md) y la rúbrica de la versión
examinada. Registrar las evidencias del examen y los cotejos que exija cada
indicador. Contrastar cada fase con su entrega original. Distinguir cumplimiento,
rectificación y competencia actual. Aplicar los niveles de crédito acordados y
dejar abiertas las discrepancias que requieran más evidencia.
Presentar los puntos y las decisiones pendientes para revisión
docente. Si se pide preparar la rúbrica sin corregir exámenes, usar
[preparación de actividades](../actividades-preparacion/SKILL.md).

## Formato de entrada y entrega para Moodle

Entregar un CSV importable con las notas y el feedback cuando el destino sea Moodle. Preparar un Excel adicional únicamente si el docente lo pide para revisión.

Para el libro, seguir [Libro acumulativo](../../docs/CALIFICACIONES.md#libro-acumulativo). Antes de cada exportación localizar la plantilla vigente, incluso si hay una copia anterior convertida. Leer solo las cabeceras del Excel. No usar ninguna de sus filas, salvo encargo expreso del profesor. Obtener identificaciones del listado oficial o de correspondencias ya verificadas. Usar el correo exacto cuando sea único. Resolver ambigüedades con el profesor. Conservar columnas ajenas y comprobar las altas, bajas y cambios de estructura. Generar los dos CSV con la utilidad, sin pedir al docente que edite configuraciones.
La hoja sin conexión de una tarea
usa su propio identificador de participante.

## Flujo

Para una defensa sin exportación, aplicar los pasos 1–5 a los materiales disponibles
y entregar la valoración, el registro y las incidencias. Omitir las operaciones
sobre hojas, perfiles, columnas y CSV en ese caso.

1. Inventariar las entregas y la exportación Moodle elegida: hoja de calificación sin conexión de una tarea o CSV del libro de calificaciones. Distinguir su identificador de participante del ID de usuario; no intercambiarlos. Resolver correspondencias con archivos explícitos cuando proceda. Separar ausencias, archivos ilegibles y entregas válidas; una falla de extracción no es una respuesta incorrecta.
2. Leer contenido y anexos pertinentes. En notebooks, examinar texto, código y salidas; no ejecutar automáticamente código de estudiantes. Una respuesta puede estar en un bloque de código o junto al texto de la pregunta.

   Antes de descontar, aplicar la [búsqueda de evidencias complementarias](references/evidencias.md) en el ejercicio entero y en otros ejercicios o fases relacionados de la misma persona, actividad y convocatoria. Citar también fórmulas y dibujos pertinentes. Distinguir la evidencia disponible de una subsanación posterior. No duplicar méritos o descuentos. Registrar los vínculos propios y complementarios por apartado en transcripciones cerradas.

   **Antes de puntuar o calibrar**, revisar las [interpretaciones admisibles](references/interpretaciones.md) del enunciado literal en cada ejercicio completo, también en correcciones individuales. Aceptar alternativas que demuestren lo esencial y conceder el máximo. Justificar cualquier descuento con un requisito incumplido bajo las lecturas defendibles. Elevar conflictos obligatorios al docente. Registrar cumplimiento inicial, subsanación y excepciones acotadas por separado.
3. Antes de la revisión individual del profesor, aplicar la [calibración transversal](references/calibracion.md) en cada lote comparable. Leer cada ejercicio entero, localizar evidencia distribuida y cotejar los originales exigidos. Normalizar la exigencia por indicador. Contrastar las mejores respuestas reales con lo esencial, conceder el máximo a todas las equivalentes que lo acrediten y justificar cada criterio sin máximo. Reaplicar la misma exigencia a todo el lote sin reescalar notas. Sin lote comparable, aplicar la rúbrica con la lectura revisada. Evaluar por criterio, registrando evidencia concreta: sección, página, celda o fragmento breve. Reconocer alternativas correctas aunque no coincidan con la solución docente.

   En exámenes presenciales y defensas, cerrar la valoración con la [revisión comprensiva](references/interpretaciones.md#revisión-comprensiva). Tras la calibración, o tras la primera valoración individual si no hay lote, revisar cada descuento antes de calcular la propuesta final. Si cambia la lectura de un criterio, volver a comparar todos los casos afectados.

4. Calcular la nota solo con la escala y ponderación establecidas. Comprobar sumas, máximos, penalizaciones autorizadas y coherencia entre casos comparables. No aplicar curvas ni cuotas. Presentar el informe comparativo privado por indicador con propuestas, pendientes motivados y ajustes docentes separados. Si cambian las fuentes o la rúbrica, avisar y recalibrar los indicadores afectados antes de cerrar.
5. Revisar cada descuento y cada máxima calificación con el mismo criterio. Preparar el [informe reservado](references/evaluacion.md#revisar-las-calificaciones) y aplicar la [guía del comentario individual](references/evaluacion.md#comentario-informativo-en-moodle) también al revisar textos. Excluir las comparaciones de todo feedback individual. Abrir con un logro demostrado cuando exista. Seguir el orden de los ejercicios y dedicar un punto a cada observación independiente. Distinguir error, omisión, contradicción e imprecisión terminológica. Reconocer lo que se entendió y explicar la lectura admitida o el requisito incumplido con evidencias de la entrega. Comprobar que el feedback y las marcas reflejan la misma decisión.
6. Guardar la evaluación estructurada con evidencias por criterio y preparar el perfil de columnas según [Calificaciones de actividades](../../docs/CALIFICACIONES.md). El agente y el profesor valoran las evidencias; la utilidad comprueba cálculos, correspondencias y exportación, sin corregir los trabajos por sí misma.
7. Generar la copia CSV con nota y comentario de los casos evaluados, preservando filas, identificadores y columnas ajenas. En Moodle, mantener un párrafo. Para exámenes y defensas, redactar dos o tres frases sin enumeraciones. Explicar en términos generales qué ha limitado la nota y, si procede, qué se ha hecho bien. Con la máxima puntuación, explicar el logro sin inventar carencias. Conservar el detalle en cada apartado. Para las demás actividades, numerar las observaciones cuando haya varias y el formato acordado lo requiera. Comprobar que cada explicación se entiende sin abrir el informe. En el CSV, escribir los comentarios nuevos en una sola línea sin recortar el contenido y verificar que el archivo se relee con la codificación y el separador indicados. Registrar la valoración vigente y su justificación. No registrar versiones anteriores de la corrección salvo petición expresa. Los datos obligatorios inconsistentes o correspondencias ambiguas bloquean la exportación; conservar el análisis cualitativo para resolverlas. No transformar entregas ausentes, ilegibles o pendientes en cero.
8. Entregar evaluación por criterio, CSV, auditoría vigente e incidencias para revisión docente. Indicar qué codificación y separador usar. En el libro, explicar los dos desplegables de identificación y el destino de cada par de columnas. Si se usa correo, elegir la columna «Dirección de correo» en «Mapa desde» y el campo «Dirección de correo» en «Mapa a». Vincular «(Real)» con la actividad existente y «(Retroalimentación)» con «Retroalimentación para» esa misma actividad. Seguir la [guía de importación](../../docs/MOODLE.md#importar-notas-y-comentarios-en-el-libro) para revisar los valores por defecto, la vista previa y el resultado. Si se usa la hoja sin conexión, comprobar las restricciones de calificación avanzada descritas en la [guía Moodle](../../docs/MOODLE.md#entregas-de-actividades).

## Resumen del lote

Desde la revisión docente, ofrecer el [resumen interactivo privado](../../docs/RESUMEN.md) del lote vigente. Si se solicita, abrirlo con la matriz de calibración desidentificada y la estructura real de ejercicios y apartados. Respetar máximos, pesos, ajustes docentes y aprobación expresa. Excluir pendientes solo de los cálculos afectados y conservar ceros comprobados. No imponer curvas ni interpretar el 50 % como aprobado. Permitir consultar desde cada celda el detalle disponible y volver al resumen.

Mantener los códigos neutros. Habilitar la opción de nombres únicamente con autorización y correspondencia oficial verificada por código y convocatoria. No incorporar los nombres al informe ni al HTML inicial. No escribir en la valoración, el feedback ni el LMS.

## Portal docente / Grade review

Distingue el resumen ejecutivo, los comentarios de cada apartado (`comments`) y el comentario final para Moodle (`feedback`). Redacta este último a partir de la valoración vigente, sin concatenar los anteriores. Tras un cambio, comprueba los tres textos y contrasta el comentario final con la ficha, su PDF y el CSV cuando proceda. Respeta las decisiones del docente.

Sigue el [control de resultados vigentes](../../docs/PORTAL.md#resultados-vigentes). Comprueba que el histograma cuenta las notas disponibles y que al avanzar y retroceder en mitad de la ficha se mantienen el criterio y la visibilidad de la cabecera con la identidad permitida y la nota actualizadas.

For exams and written defenses, write a separate two or three sentence Moodle comment explaining the overall reasons for the grade. Keep detailed feedback by section. Check current reports, score distributions and the sticky identity and grade while switching students at the same criterion. Preserve anonymity and teacher decisions. Retire only verified obsolete outputs within the authorized scope.

Para toda actividad, prepara dos tipos de resumen ejecutivo basados en la rúbrica y la evidencia. En el general, explica los resultados, fortalezas, dificultades e incidencias con datos del grupo. En cada ficha, explica el desempeño, lo que determinó la puntuación y el siguiente paso. Revisa las justificaciones de todos los criterios con el original y un localizador concreto. Señala discrepancias al docente sin racionalizar una nota injustificada. Conserva los comentarios previos cuando se solicite solo una revisión.

Vincula las fichas globales únicamente por identidad verificada. Comprueba los campos aptos para revisión y excluye notas privadas, documentos colectivos y datos de terceros. Genera el informe general en Markdown y PDF con la [guía del portal](../../docs/PORTAL.md). Comprueba las dos entradas de la web y la descarga de la ficha individual. Si cambian las decisiones, revisa las síntesis y regenera los informes antes de usarlos.

For every activity, write an evidence-based class summary and an individual executive summary for each student. Verify every rationale against the rubric and submission. Report conflicts privately. Link students only by verified identity. Audit shared fields, downloads and attachments before enabling student review. Regenerate summaries and both class reports after edits.

Al terminar una corrección autorizada en el esquema numerado, sigue la [guía del portal](../../docs/PORTAL.md). Conserva los resultados legibles en la carpeta de la actividad. Guarda los datos técnicos de revisión en gestión, fuera del mapa y del catálogo. Respeta los ajustes y las aprobaciones. Actualiza el panel y el acceso de la actividad con `python scripts/portal.py preparar CURSO --lang es` y verifica la coincidencia de notas, comentarios y evidencias. Si falta información, muestra solo lo comprobado. No conviertas una regeneración del visor en una nueva evaluación.

Para abrir la edición desde Codex usa `python scripts/portal.py editar CURSO --actividad MODALIDAD/ID`. Reutiliza la sesión del curso y la vía de guardado del servidor. No copies programas a las carpetas de correcciones ni publiques calificaciones en el LMS.

For English, regenerate the private course and activity views with `--lang en` after a grading update. Use the existing activity ID and the same editing session. Verify the results against the current records. Keep the public teaching catalogue free of private assessment data.

## Cierre

Entregar una tabla de evaluación por criterio o el formato pedido, comentarios individuales y un resumen de dificultades del grupo sin exponer datos innecesarios. Distinguir notas calculadas, casos pendientes y comprobaciones no realizadas. Para informes extensos, entregar Markdown y PDF cuando el entorno permita verificarlo.

Para feedback de cuestionarios ya puntuados con un manifiesto, usar
[generar feedback](../cuestionarios-observaciones-calificaciones-alumnado/SKILL.md). Esa tarea conserva
las notas existentes; la corrección de entregas usa las puntuaciones justificadas
de esta evaluación.

## Sugerir el siguiente paso

Invocar [Proyecto docente: ayuda](../proyecto-docente-ayuda/SKILL.md) para preparar
el [cierre contextual de los flujos](../../docs/FLUJOS-DOCENTES.md), una sola vez
por respuesta y reutilizando el contexto y las comprobaciones disponibles:
proponer de uno a tres pasos pertinentes basados en resultados comprobados,
sin iniciar otra tarea por el mero hecho de sugerirla. Priorizar revisar incidencias y preparar la importación manual del CSV ya generado. Si resulta útil, ofrecer una actividad o material de refuerzo basado en dificultades agregadas, sin incorporar datos personales a la wiki.

En cursos portables, si la actividad tiene número y título, usa `docencia.portable.activity_name(tipo, numero, titulo_breve)` para la carpeta nueva. Ejemplo: `practica-04-antenas`. Conserva las rutas existentes salvo migración aprobada.
For numbered activities with titles, use `activity_name(kind, number, short_title)` for new folders, e.g. `lab-04-antennas`. Preserve existing paths unless a migration is approved.


Si se consultó contenido del mapa, el agente principal aplica al cierre la [mejora continua](../../docs/MAPA-DOCENTE.md#mejora-continua) según la modalidad del curso. No repetirla al orientar, mantener el mapa o mostrar vistas.
