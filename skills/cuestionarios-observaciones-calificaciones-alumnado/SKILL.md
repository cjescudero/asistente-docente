---
name: cuestionarios-observaciones-calificaciones-alumnado
description: "Generar feedback conceptual individual y CSV para reimportar en Moodle desde resultados y calificaciones de cuestionarios, el manifiesto del cuestionario y sus metadatos. Guiar al profesor paso a paso para que descargue los resultados e importe los comentarios. No usar para corregir ensayos o notebooks, cambiar calificaciones sin autorización, crear bancos ni reconstruir modelos sin manifiesto. Give students conceptual feedback using question-level Moodle results and a frozen quiz manifest. E.g. “Give my students feedback on their quiz” or “Help me import quiz feedback into Moodle.”"
---

# Cuestionarios: observaciones sobre calificaciones para el alumnado

Follow the [language settings](../../docs/LANGUAGES.md) for this task. Example request: **“Give my students feedback on their quiz.”**

Convertir resultados del cuestionario en orientaciones de aprendizaje trazables. Por defecto, explicar qué conceptos conviene repasar sin revelar preguntas, letras correctas ni soluciones del cuestionario.

Si el docente pide expresamente [español conciso](../espanol-conciso-redaccion/SKILL.md) o [inglés técnico claro](../ingles-tecnico-claro-redaccion/SKILL.md), invocar la skill elegida y aplicarla al texto indicado dentro de este encargo. Una preferencia expresa para el curso rige en el idioma correspondiente.

## Contexto del proyecto

Invocar la [revisión de coherencia](../proyecto-docente-revision-coherencia/SKILL.md) y comprobar la [versión de la convocatoria](../../docs/CONVOCATORIAS.md) antes de asociar respuestas. Contrastar el manifiesto y los bancos congelados que se utilizaron. Si falta evidencia, suspender solo el cruce afectado. Conservar las notas y no inventariar respuestas ni comentarios individuales.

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

En `curso-v4`, conservar exportaciones e identificación en
`Entregas/<evaluacion>/<convocatoria>/recibidos/`; guardar comentarios, copias
actualizadas, auditoría e incidencias en `correccion/` del mismo lote. Todo ese contenido queda fuera de la wiki. Esa exclusión no impide el feedback expresamente solicitado.

## Acompañamiento del profesor

Para [otro LMS](../../docs/OTROS-LMS.md#devolver-notas-y-comentarios), comprobar si exporta resultados por pregunta, modelo e intento. Guiar al profesor a la vía privada apropiada. Conservar las notas y no prometer la reimportación del CSV de Moodle.

Al guiar al profesor en Moodle, aplicar el [protocolo de acompañamiento](../../docs/MOODLE.md#acompañamiento-en-moodle). El profesor realiza cada operación. Indicarle un paso y esperar a que confirme el resultado antes de continuar. No ofrecer realizar las operaciones en su nombre. No pedir credenciales ni trasladar datos del alumnado a la wiki.

Si necesita las exportaciones, seguir [Resultados y calificaciones](../../docs/MOODLE.md#exportar-los-resultados) por modelo. Si ya hay un CSV revisado para importar, comprobar procedencia, versión, nota vigente e incidencias y continuar desde la revisión docente sin sobrescribir el trabajo.

## Entradas y comprobaciones

Leer el manifiesto oficial, sus snapshots y los metadatos conceptuales. Se necesita
detalle por pregunta: una nota global no permite inferir dificultades conceptuales.
Leer encabezados y filas necesarias de los CSV para identificar columnas; no
inspeccionar datos de estudiantes ajenos al encargo. Si el comentario debe ir al
libro de calificaciones, pedir una exportación vigente y una correspondencia
explícita con los resultados detallados. Revisar el [contrato de feedback](../../docs/CONTRATOS.md)
y la [guía Moodle](../../docs/MOODLE.md).

La configuración JSON debe identificar la columna de estudiante, modelo, estado y feedback, y mapear preguntas a columnas y máximos. Si distintos modelos usan encabezados o escalas diferentes, usar los mapas por modelo. No deducir el identificador, la escala ni el modelo por el nombre del archivo cuando los datos sean ambiguos.

## Flujo

1. Comprobar integridad del manifiesto y correspondencia de los modelos con la exportación. Usar el banco congelado del cuestionario, no el banco actual del curso.
2. Configurar identificadores como texto, separador y significado de valores vacíos y ausencias. Distinguir cero, respuesta en blanco, no presentado, columna ausente y archivo no legible.
3. Revisar duplicados, estudiantes en varios modelos, columnas necesarias y valores fuera de escala. Para el libro de calificaciones, cruzar solo por identificadores declarados, conservando su nota original. Registrar incidencias; no elegir silenciosamente una fila ni convertir datos ausentes en errores del estudiante.
4. Ejecutar `python "$ASISTENTE_DOCENTE/scripts/docencia.py" build-feedback "Material generado por IA/cuestionarios/parcial-01/_datos_internos/manifest.json" --input Entregas/parcial-01/ordinaria/recibidos/resultados.csv --config feedback.json --output Entregas/parcial-01/ordinaria/correccion/feedback`. Repetir `--input` para varios archivos. Localizar la raíz instalada en `ASISTENTE_DOCENTE` y resolver las entradas y salidas en el espacio del curso conforme a [uso](../../docs/USO.md).
5. Revisar el informe de incidencias antes de usar un CSV. Los datos obligatorios ambiguos o incompletos impiden exportar CSV; resolver la fuente o la configuración y repetir, sin parchear comentarios a ciegas. En modo detallado, una selección individual vacía o no interpretable genera un aviso y conserva el feedback conceptual, sin inventar una respuesta.
6. Priorizar hasta tres dificultades mediante la proporción de puntos perdidos y la cantidad de evidencias. Por defecto, considerar acusada una dificultad con menos del 50 % de puntuación en un concepto evaluado por al menos dos preguntas; un fallo aislado es un aspecto a revisar. Estos parámetros son configurables: explicar el alcance de la evidencia, sin diagnosticar una causa psicológica.
7. Comprobar comentarios de acierto total, fallo parcial, blanco, no presentado, evidencia escasa y conceptos sin metadatos. Usar orientaciones de repaso y referencias a materiales accesibles al estudiante; no enlazar soluciones, rúbricas ni cuestionarios reservados.
8. Entregar CSV por modelo, informe de ejecución y, solo si se solicita, consolidado mediante `--consolidated`. El modo `--detailed` requiere petición expresa y datos suficientes; no activarlo por defecto.

## Criterios de salida

Conservar notas, identificadores y columnas ajenas al feedback. Dejar vacío el comentario de no presentados. Cuando falten conceptos u orientaciones, señalar la limitación y no inventar consejos específicos. Los comentarios deben ser respetuosos, breves y accionables, sin incluir información de otras personas.

Moodle muestra el comentario en un único párrafo. Si se seleccionan varios conceptos, numerarlos en línea con `1)`, `2)`, `3)` y agrupar en cada uno la dificultad observada, la evidencia de las preguntas, la orientación y el material de repaso autorizado. Si solo hay un concepto, prescindir de la numeración. Releer el texto seguido para comprobar que se entiende a qué dificultad corresponde cada explicación. Mantener el detalle de respuestas reservado al modo solicitado.

Antes de que el profesor suba el archivo, presentar el feedback al profesor, ajustar y repetir la revisión hasta su conformidad. Seguir [Reimportar comentarios](../../docs/MOODLE.md#reimportar-comentarios). Preparar solo las filas aprobadas, con el identificador, la nota original vigente y el comentario del mismo elemento. No cargar el CSV de resultados por pregunta. Explicar el efecto de sobrescritura y guiar al docente para que compruebe la vista previa antes de confirmar la importación en Moodle. Usar [check-moodle-feedback](../../docs/MOODLE.md#verificación-local-de-comentarios) antes de adjuntar y con la exportación posterior para contrastar notas y comentarios. Detenerse ante cualquier diferencia inesperada. Generar un CSV no prueba que Moodle lo haya aceptado. Para valorar trabajos abiertos con rúbrica, usar [evaluar entregas](../actividades-evaluacion/SKILL.md).

## Sugerir el siguiente paso

Invocar [Proyecto docente: ayuda](../proyecto-docente-ayuda/SKILL.md) para preparar
el [cierre contextual de los flujos](../../docs/FLUJOS-DOCENTES.md), una sola vez
por respuesta y reutilizando el contexto y las comprobaciones disponibles:
proponer de uno a tres pasos pertinentes basados en resultados comprobados,
sin iniciar otra tarea por el mero hecho de sugerirla. Proponer revisar incidencias y comentarios antes de guiar al profesor en la importación; cuando haya evidencia suficiente, ofrecer apuntes, diapositivas visuales individuales o actividades de refuerzo sin exponer resultados individuales.

En cursos portables aplica la [convención de nombres](../../docs/PORTABLE.md) a las nuevas rutas descriptivas y consulta los espacios configurados. Conserva los originales y los nombres técnicos obligatorios. Para calificaciones sigue la [organización por modalidad](../../docs/ASSESSMENTS.md).
In portable courses use [portable names](../../docs/PORTABLE.md) for new descriptive paths, preserve originals and required technical names, and follow the [assessment layout](../../docs/ASSESSMENTS.md) for grades.


Si se consultó contenido del mapa, el agente principal aplica al cierre la [mejora continua](../../docs/MAPA-DOCENTE.md#mejora-continua) según la modalidad del curso. No repetirla al orientar, mantener el mapa o mostrar vistas.
