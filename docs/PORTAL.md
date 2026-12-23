# Portal de correcciones / Grade review

## Consultar o editar

En un curso nuevo con el [árbol numerado](PROYECTO-DOCENTE.md), abre `04-evaluaciones/consultar-correcciones.html`. Desde la carpeta de una actividad, abre `consultar-correccion.html`. La consulta funciona sin Codex ni servidor. Copia el curso completo, incluida la carpeta de gestión oculta, y conserva las rutas internas. Comprueba la fecha de la vista. Una copia desconectada no puede advertir de cambios posteriores.

Para editar, pide a Codex «Abre la corrección de esta actividad» o abre **Editar correcciones** en Finder. El equipo de edición necesita el plugin. Registra la instalación en cada Mac con `python scripts/portal.py instalar` desde el plugin y repite el registro si cambia su ubicación. No registres una copia de desarrollo temporal como instalación definitiva.

Después de comprobar una corrección o actualizar el plugin, regenera los accesos del proyecto con el comando de preparación. Para un curso existente comprueba primero las [rutas compatibles](ASSESSMENTS.md). Conserva los nombres de las carpetas y acuerda cualquier migración. El comando de edición admite el identificador de una actividad. Omítelo para abrir el curso.

```sh
python scripts/portal.py preparar CURSO --lang es
python scripts/portal.py editar CURSO --actividad practicas/practica-04-antenas
python scripts/portal.py editar CURSO --detener
```

## Review or edit

Open `04-assessments/review-grades.html` in a new numbered course or `review-activity.html` in an activity folder. Read-only review works offline without Codex. Copy the whole course, including hidden management files. Check the version date. A detached copy cannot detect later changes.

For editing, ask Codex to open the activity or launch **Edit grades** in Finder. Register the installed plugin on each Mac with `python scripts/portal.py instalar` and repeat if its location changes. Run these commands from the plugin. Regenerate the course views after grading or upgrading. Check the [existing layout](ASSESSMENTS.md) before adapting a course. Omit the activity ID to open the course.

```sh
python scripts/portal.py preparar COURSE --lang en
python scripts/portal.py editar COURSE --actividad labs/lab-04-antennas
python scripts/portal.py editar COURSE --detener
```

## Resúmenes y revisión individual / Summaries and student review

En «Actividades» se abre la tabla del grupo. Selecciona una puntuación para comprobar su justificación. «Volver» recupera la fila y los filtros. En «Estudiantes», abre la ficha global y elige una actividad. «Mostrar nombres» opera solo en la sesión docente. En «Revisión con estudiante» se abre una pestaña aparte con los datos autorizados de esa persona. Muestra solo esa pestaña durante la tutoría. La carpeta del curso contiene información privada.

Para preparar las dos versiones del informe general, usa el entorno PDF del plugin con Chromium. El informe se guarda en la carpeta de la actividad. «Descargar PDF» genera localmente la ficha o resumen global seleccionado. El escaneo anotado se abre como PDF aparte. Los cambios invalidan las síntesis afectadas. Reescribe los campos `executive`, retira el indicador `stale` tras comprobarlos y vuelve a generar los informes. Los documentos ya descargados conservan su versión anterior.

Open a score in Activities or a profile in Students. Back restores filters and position. Share only the separate Student review tab. The course folder remains private. Use the plugin PDF environment and Chromium to produce Markdown and PDF class reports. Download individual records and profiles offline, with approved scans in a separate file. After edits, update affected summaries, clear `stale` once verified and regenerate the reports. Previously downloaded files retain their version.

```sh
python scripts/portal.py preparar CURSO
python scripts/portal_reports.py CURSO
```

## Datos para la revisión / Review records

Usa `person` como identificador opaco estable solo tras verificar el correo único del listado oficial. Sin este campo, cada fila queda aislada. Marca `shareable` como verdadero solo después de comprobar el contenido de la ficha, los comentarios, las evidencias y los adjuntos. Con `issue` en un criterio, su explicación y evidencia quedan pendientes en esa vista. Guarda el PDF individual autorizado en la subcarpeta técnica `individual` de la actividad e indica su nombre en `scan`. Usa `section` y `sheet` para el apartado y la página de esa copia. El campo `resources` permite limitar los nombres de documentos vigentes. Contrasta los duplicados por cabeceras, identidad y contenido, sin deducir su vigencia del nombre.

Use a stable opaque `person` only after a unique official identity match. Otherwise the row stays separate. Set `shareable` to true only after checking all fields and attachments. A criterion with an `issue` withholds the explanation and evidence. Put the approved individual PDF under the activity management subfolder `individual` and set `scan` to its filename. Use `section` and `sheet` for the item and page. List current filenames under `resources`. Resolve duplicate versions using identities, headers and content.

Mantén los informes y archivos de resultados en la carpeta de la actividad. Guarda los datos de revisión estructurados en gestión. Por ejemplo, `gestion-del-proyecto/evaluaciones/actividades/practicas/practica-04-antenas/revision-portal.json`. Usa un código único por estudiante y conserva la escala original. No inventes máximos, puntuaciones ni criterios a partir de un CSV parcial.

Keep reports and activity results in the activity folder. Store structured review records under management, e.g. `project-management/evaluaciones/actividades/labs/lab-04-antennas/revision-portal.json`. Use a unique student code and the actual grading scale. Do not infer missing maxima, scores or criteria from a partial CSV.

```json
{
  "title": "Óptica",
  "executive": "El trazado es correcto. Queda por explicar la convención del signo.",
  "rows": [{
    "code": "E01", "person": "verified-a", "shareable": true,
    "executive": "Has trazado el rayo correctamente. Explica desde qué eje mides el ángulo.", "max": 8, "score": 6,
    "feedback": "Justifica el signo del ángulo.",
    "criteria": [{
      "id": "A", "label": "Trazado y signo", "reference": "p. 2", "max": 8, "score": 6,
      "reason": "Falta justificar el sentido del giro.",
      "evidence": "Figura 1, página 2"
    }]
  }]
}
```

Para un CSV histórico con una sola pareja de nota y comentario de Moodle, comprueba los encabezados, el orden y la escala. Si aún no hay revisión estructurada, puedes guardar `escala.json` junto a los datos técnicos de la actividad. Usa `{"max": 8}` solo si la nota máxima es 8. Tras preparar el portal, coteja cada fila con el original. Los códigos de fila no prueban una identidad. Si faltan datos suficientes, conserva el acceso a los documentos disponibles.

For a legacy Moodle CSV with a single grade and feedback pair, verify the headers, order and scale. If there is no structured review yet, add `escala.json` in the activity management folder. Set `{"max": 8}` only when the maximum is 8. Check every imported row. Row numbers do not establish identity. Keep a document-only view if information is missing.

Conserva las evidencias vinculadas y sus fuentes juntas. Si cambian, revalida antes de regenerar los resultados. El portal es privado. Ocultar identidades en pantalla no limita el acceso a los archivos. Excluye todas las evaluaciones del mapa y del catálogo. La edición no publica notas en Moodle.

Keep linked evidence and its sources together. Revalidate changed records before regenerating results. The portal is private. Hiding names does not secure the files. Exclude assessments from the map and catalogue. Editing does not publish grades to Moodle.

## Actividades con un visor propio / Custom activity viewers

Si una actividad anterior utiliza un adaptador local, comprueba su procedencia y revisa el código antes de habilitar la edición en ese equipo. Tras un cambio, repite la comprobación. Solo para un adaptador revisado y autorizado, ejecuta `python scripts/portal.py autorizar-adaptador CURSO --actividad MODALIDAD/ID`. Para abrir la revisión de manuscritos compatible usa `python scripts/portal.py escaneos CURSO --actividad MODALIDAD/ID`. Las actividades ordinarias no necesitan adaptador.

For a legacy local adapter, verify its origin and inspect the code before enabling editing on that device. Repeat the check after changes. Run `autorizar-adaptador` only for an explicitly trusted adapter. Use `escaneos` for compatible manuscript review. Standard activities need no adapter.

## Resultados vigentes

1. Contrasta los datos de revisión con la decisión docente. Conserva el resumen ejecutivo y las explicaciones por apartado en la ficha. En exámenes y defensas, el comentario de Moodle ocupa un párrafo de dos o tres frases sobre los motivos generales de la nota. Comprueba que aparece al final de la ficha y en su PDF.
2. Genera el informe general en Markdown y PDF y las fichas individuales bajo demanda. Revisa los accesos y los enlaces desde la actividad y el índice. Comprueba también los CSV vigentes, si existen.
3. Identifica los derivados sustituidos por su contenido y procedencia. Cuando se haya autorizado su retirada, elimina solo los duplicados y las versiones que ya tengan sustituto comprobado. Conserva originales, evidencias, anotaciones vigentes y decisiones docentes. Guarda las comprobaciones internas en gestión y actualiza sus enlaces. Ante una duda, conserva el archivo e indica qué falta por comprobar.
4. Cada barra cuenta las notas de un intervalo. Comprueba que la suma coincide con las notas numéricas, incluidos los ceros. Cada límite pertenece al intervalo que empieza en él, salvo el máximo, que entra en el último. Las notas pendientes sin valor se excluyen.
5. Con una ficha desplazada hasta un criterio, pulsa **Siguiente** y **Anterior**. Comprueba el criterio común, la nota sobre el máximo y el estado. Activa y oculta los nombres y repite en móvil. La ficha global identifica a la persona sin atribuirle una nota conjunta.

### Current results

Keep the current class reports in Markdown and PDF. Generate individual PDFs on demand. Check links and compare the final Moodle comment with the individual view, PDF and any authorized CSV. Only remove verified superseded outputs when authorized. Preserve evidence and teacher decisions. Test the histogram counts, including zero and the maximum, and switch students at a shared criterion on desktop and mobile with names hidden and shown.
