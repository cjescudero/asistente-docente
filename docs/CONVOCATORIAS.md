# Conservar la versión utilizada en cada convocatoria

Al distribuir una actividad, indica al agente qué versión has utilizado. Por ejemplo, **«Ya he entregado la práctica 2. Conserva este enunciado y esta rúbrica para la convocatoria ordinaria»**. También puedes hacerlo con un cuestionario ya preparado. Después puedes pedir **«Comprueba que vamos a corregir con los criterios que recibieron los estudiantes»**.

El asistente identifica los documentos, conserva las evidencias docentes y las contrasta con los archivos actuales. Corregir una errata o trasladar una carpeta no cambia las condiciones aplicables al alumnado. Si la rúbrica ha cambiado, el asistente expone la diferencia antes de corregir. Para una edición posterior utiliza otra convocatoria. La comparación deja intactas las notas y el contenido de Moodle.

## Cuándo utilizar el registro

- **Al distribuir o utilizar una actividad.** El profesor confirma la convocatoria y los archivos aplicables. Registrar la versión distribuida, sus plantillas, los criterios de corrección y, cuando proceda, la solución docente. Declarar por separado los anexos y recursos externos necesarios para interpretar los documentos. Una carpeta titulada «final» y la fecha de modificación resultan insuficientes para identificar esa versión.
- **Al utilizar un cuestionario.** Registrar el `manifest.json` de la carpeta correspondiente. El asistente guarda el manifiesto y verifica los bancos congelados, los metadatos, la selección y los archivos de los modelos declarados. Conserva íntegra la carpeta original, incluidos sus ficheros internos. El registro evita duplicar los bancos. Para preparar comentarios, utilizar el manifiesto comprobado en su carpeta original, junto a sus copias congeladas.
- **Antes de corregir o devolver comentarios.** Comparar la convocatoria pertinente. Para una actividad, emplear los criterios y documentos preservados. Si hay diferencias, explicar cuáles afectan a la corrección. Si ya hay entregas o calificaciones, conservarlas y consultar las dudas antes de continuar con la parte afectada.
- **Si faltan evidencias.** Pedir al profesor la versión que realmente utilizó. Evitar reconstruir la convocatoria con documentos actuales sin su confirmación. Si faltan herramientas, contrastar las copias disponibles y comunicar qué queda pendiente de verificación.

## Procedimiento para el agente

El agente gestiona las rutas y los comandos. El profesor puede trabajar por conversación. Usar proyectos `curso-v4`, identificar la actividad y la convocatoria sin datos personales y comprobar que el catálogo refleja los últimos cambios. La operación de guardar exige un encargo explícito. Para una consulta de solo lectura utilizar únicamente la comparación.

Preparar fuera del curso un JSON de etiquetas y rutas relativas a la raíz del proyecto. Usar las ubicaciones reales, con separadores `/`. Este ejemplo conserva dos documentos de una actividad.

```json
{
  "enunciado": "03-material-generado-ia/practica-02/alumnado/enunciado.pdf",
  "rubrica": "03-material-generado-ia/practica-02/docente/rubrica.md"
}
```

Para un cuestionario, el JSON podría contener solo el manifiesto.

```json
{
  "cuestionario": "03-material-generado-ia/cuestionarios/tema-01/_datos_internos/manifest.json"
}
```

Usar identificadores y etiquetas de 1 a 64 caracteres ASCII. Empezar por una letra o un dígito y continuar con letras, dígitos, guiones o guiones bajos. Evitar los nombres reservados de Windows y las variantes que solo cambian en mayúsculas.

```sh
python scripts/docencia.py coherence-freeze RUTA --assessment practica-02 --sitting 2026-ordinaria --files ARCHIVO_JSON
python scripts/docencia.py coherence-compare RUTA --assessment practica-02 --sitting 2026-ordinaria
```

| Resultado | Actuación |
| --- | --- |
| `frozen` | Se creó la evidencia de esta convocatoria. |
| `unchanged` | Ya existía la misma captura. Se mantiene la fecha original. |
| `current` | Coinciden los archivos comprobados. El agente aún debe valorar la coherencia de los contenidos y la correspondencia con esa convocatoria. |
| `review` | Ha cambiado un original o falta acceso. Consultar el detalle y las copias históricas íntegras de la actividad. Evitar aplicar criterios posteriores por accidente. |
| `blocked` | Se detectó una restricción o un problema de integridad. Suspender el uso afectado, comprobar la sincronización, recuperar la copia correcta o consultar al profesor. |
| `missing` | No hay un registro para ese par de identificadores. Localizar la versión distribuida con el profesor. |

El detalle `files` contiene una entrada por etiqueta. `snapshot` identifica la copia docente dentro de la gestión. `path` indica la ubicación actual cuando se puede verificar. Si el catálogo identificó un traslado, se sigue la identidad del archivo o de la carpeta del cuestionario. Si ya existe un registro, cualquier intento de sustituirlo por otra versión se rechaza.

## Integridad y privacidad

Solo usar documentos docentes expresamente identificados en los espacios de materiales de la asignatura o generados. Respetar las fuentes seleccionadas y las exclusiones. Con la selección del mapa aplazada, la captura explícita de un documento conserva la selección pendiente. No incluir datos personales, entregas, correcciones individuales, hojas de notas ni archivos de gestión. Revisar el contenido cuando haya dudas sobre la naturaleza de un archivo. El agente detiene la captura ante indicios de listas o calificaciones en la ruta. Los nombres de archivo por sí solos no permiten detectar todos los datos personales guardados por error en materiales docentes.

El registro queda en `<gestión>/convocatorias/<actividad>/<convocatoria>/registro.json` junto a las copias privadas. El catálogo ancla la huella SHA-256 del registro y el historial recoge la operación. La comprobación compara los bytes de los archivos. Conservar juntos el catálogo, el historial y los registros. Si una interrupción dejó una carpeta sin su huella en el catálogo, resolver el conflicto antes de volver a guardar. Las huellas ayudan a detectar cambios, pero carecen de firma electrónica. Revisar los permisos efectivos del almacenamiento y mantener una copia de seguridad.

## English

Ask **“I have distributed this assignment. Keep the brief and rubric for this sitting.”** Before grading, ask **“Check that we are using the version the students received.”** Only confirm files that were actually used. Exclude submissions, grades, individual feedback and personal data. For quizzes, select the manifest and preserve the original quiz folder with all frozen sources. The assistant compares files without changing grades. If it finds a mismatch, use the verified historical assignment documents and resolve any material doubts before grading. If the record is missing, restricted or damaged, recover the actual evidence with the teacher. A new sitting gets its own record.
