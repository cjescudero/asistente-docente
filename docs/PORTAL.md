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

## Datos para la revisión / Review records

Mantén los informes y archivos de resultados en la carpeta de la actividad. Guarda los datos de revisión estructurados en gestión. Por ejemplo, `gestion-del-proyecto/evaluaciones/actividades/practicas/practica-04-antenas/revision-portal.json`. Usa un código único por estudiante y conserva la escala original. No inventes máximos, puntuaciones ni criterios a partir de un CSV parcial.

Keep reports and activity results in the activity folder. Store structured review records under management, e.g. `project-management/evaluaciones/actividades/labs/lab-04-antennas/revision-portal.json`. Use a unique student code and the actual grading scale. Do not infer missing maxima, scores or criteria from a partial CSV.

```json
{
  "title": "Óptica",
  "rows": [{
    "code": "E01", "max": 8, "score": 6,
    "feedback": "Justifica el signo del ángulo.",
    "criteria": [{
      "id": "A", "max": 8, "score": 6,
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
