# Evaluaciones por modalidad / Assessment categories

[Portal de correcciones y acceso por actividad / Course and activity grade review](PORTAL.md)

Para el [libro acumulativo](CALIFICACIONES.md#libro-acumulativo), elige la exportación de Moodle vigente en la raíz y el listado oficial independiente. Si hay varias plantillas posibles, confirma cuál usar. Consulta solo las cabeceras de la plantilla. Guarda el informe junto al CSV individual de cada actividad. Con el portal, conserva la auditoría técnica en la carpeta de gestión de esa actividad. Conserva las entregas originales en su modalidad. Las hojas de calificación sin conexión mantienen su propio procedimiento.

| Uso / Purpose | Español | English |
| --- | --- | --- |
| Raíz / Root | `04-evaluaciones/` | `04-assessments/` |
| Modalidades / Categories | `practicas`, `trabajos`, `examenes` | `labs`, `assignments`, `exams` |
| Salida relativa a la raíz / Relative output | `<tipo>/correcciones/<actividad>/` | `<type>/grading/<activity>/` |
| Acumulado en la raíz / Shared book in root | `calificaciones-y-comentarios.csv` | `grades-and-feedback.csv` |
| Extracto individual / Activity extract | `actividad-calificaciones-y-comentarios.csv` | `activity-grades-and-feedback.csv` |

Admite otras modalidades. Usa una carpeta distinta para cada actividad. Mantén el nombre del extracto existente si ya está vinculado a la auditoría. Revisa cualquier acumulado anterior antes de migrar. Requiere aprobación de las rutas y comprueba la conservación de los registros. Exporta una actividad cada vez. Excluye toda la raíz del mapa y del catálogo docente.

Choose the current Moodle template in the assessment root and an independent roster. Confirm ambiguous choices. Read only the template header. Keep original submissions under their category. When using the portal, keep technical audits in the management folder for that activity. Export one activity at a time, using its own output folder. Reuse verified legacy extracts. Resolve competing gradebooks before migration, approve paths and verify preserved records. Exclude all assessment data from the course map and catalogue. Offline grading sheets retain their own workflow.

En cursos portables, si la actividad tiene número y título, usa `docencia.portable.activity_name(tipo, numero, titulo_breve)` para la carpeta nueva. Ejemplo: `practica-04-antenas`. Conserva las rutas existentes salvo migración aprobada.
For numbered activities with titles, use `activity_name(kind, number, short_title)` for new folders, e.g. `lab-04-antennas`. Preserve existing paths unless a migration is approved.
