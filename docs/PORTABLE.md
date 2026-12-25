# Nombres y migración / Portable courses

Al iniciar un curso vacío crea con `python scripts/docencia.py init-project RUTA` el [árbol numerado](PROYECTO-DOCENTE.md) en el idioma elegido para las carpetas. Desde la raíz del plugin usa el intérprete preparado. Para ejecutar desde otra carpeta incluye la raíz del paquete en PYTHONPATH. El primer ejemplo de abajo muestra una previsualización alternativa. Para aplicar ese ejemplo añade `--apply`. El encargo de iniciar un curso vacío ya incluye la creación de las carpetas y de `AGENTS.md`. Usa `--language` para la conversación. Tanto aquí como en `init-project --portable`, puedes indicar `--layout-language` para los nombres de las carpetas nuevas y `--output-language` para el idioma habitual de los materiales. Ambos toman por defecto el idioma de conversación en un curso nuevo.

```sh
python -m docencia.portable RUTA --language es --layout-language en --output-language es
python -m docencia.portable --name "Práctica 1" --extension pdf
```

Usa `docencia.portable.portable_name` para nuevas rutas descriptivas. Emplea minúsculas ASCII, guiones, dos dígitos para ordinales y fechas AAAA-MM-DD. Comprueba colisiones y longitud total según el destino. Conserva la ortografía en los documentos, los originales, nombres técnicos, identificadores y referencias congeladas. Consulta [evaluaciones](ASSESSMENTS.md).

## Elegir y comprobar la estructura

Ofrece el árbol numerado completo también cuando haya materiales. Elegir carpetas no autoriza traslados. Una adaptación con las raíces estándar 01, 03 y 04 y sin configuración previa prepara por defecto el árbol completo, incluida 05. Con otras raíces se mantienen los espacios propios. Para limitar la creación estrictamente a las raíces asignadas, incluso si coinciden con la numeración, indica `--layout custom`. Usa `--layout numbered` para pedir expresamente la estructura completa. No se sustituyen raíces personalizadas incompatibles.

En un curso ya configurado, consulta `check-project`. La clave `layout` distingue el árbol acordado del estilo de los nombres. Si falta esa decisión y las raíces son compatibles, `optional_directories` muestra carencias posibles. Pregunta si se desea completar el árbol o registrar la opción personalizada. Para la estructura numerada, `missing_directories` enumera las carpetas acordadas ausentes. Previsualiza, confirma con el docente y ejecuta sin volver a indicar fuentes ni preferencias:

```sh
python scripts/docencia.py init-project RUTA --layout numbered --dry-run
python scripts/docencia.py init-project RUTA --layout numbered
python scripts/docencia.py check-project RUTA
```

La reparación conserva el plan, los archivos y permisos existentes, la selección y las instrucciones manuales. Detente ante colisiones o propuestas de cambio de instrucciones. Revisa los avisos al cerrar. La creación de carpetas en una adaptación no analiza las entregas ni prepara automáticamente el portal.

En `02-organizacion-curso-academico/` guarda planificación, horarios, calendario y semanas lectivas. En `alumnado/` reserva el listado oficial, los asuntos particulares y los informes de apoyo a la diversidad. Usa `salidas-de-campo/` para las salidas y autorizaciones. Mantén toda la 02 fuera del catálogo docente, la wiki y las vistas del alumnado. Comprueba los permisos del almacenamiento por separado.

For existing materials, offer the complete numbered tree or preserve custom roots. Use `--layout numbered --dry-run` to preview missing folders and remove `--dry-run` after confirmation. Use `--layout custom` for the assigned roots only. Keep timetables, calendar and teaching weeks in `02-course-management/`, private rosters, individual matters and support reports in `student-records/`, and trip arrangements in `field-trips/`. Exclude this area from the teaching catalogue, map and student views.

## Adaptar una carpeta con materiales

Ofrece las [tres opciones en orden](PROYECTO-DOCENTE.md#elegir-cómo-organizar-las-carpetas). Para ordenar por contenido o trasladar el árbol intacto en una carpeta aún sin configurar, sigue estos pasos.

1. Prepara fuera del curso los pares relativos en un JSON, por ejemplo `{"Tema 1":"01-material-docente/Tema 1","guia.pdf":"01-material-docente/guia.pdf"}` para el traslado intacto. Usa solo originales docentes identificados. No muevas la raíz, el propio destino, carpetas de gestión o entregas. Revisa las agrupaciones mixtas con el docente.
2. Previsualiza con `python scripts/docencia.py plan-migration RUTA --moves PARES.json`. Este comando solo analiza. Comprueba colisiones y enlaces, muestra qué se quedará y cada traslado propuesto y espera la aprobación de los pares exactos.
3. Revalida el subconjunto aceptado y sus huellas justo antes de actuar. Con las herramientas de archivos crea solo los destinos acordados que falten y mueve las unidades aprobadas sin fusionar ni sobrescribir. Verifica huellas y enlaces. Si hay cambios o interrupción, detente, comprueba los movimientos ya realizados y revisa lo pendiente antes de continuar. Sin las utilidades de comprobación, aplaza los traslados.
4. Usa las rutas finales para las asignaciones del curso y la conciliación. Si eligió mantener la ubicación, pasa directamente a las asignaciones existentes. No incluyas toda la raíz como fuente para recoger archivos sueltos. Si ya hay configuración, respétala y usa los procedimientos de catálogo y migración del curso.

Para las rutas nuevas sigue el árbol portable en el idioma acordado y elige las modalidades de evaluación que correspondan. Por ejemplo, si el docente conserva `Material de clase/`, asígnala a `sources` y crea `03-material-generado-ia/` y `04-evaluaciones/` si están acordadas y faltan. Para una práctica 1 titulada Antenas, la corrección se guardaría en `04-evaluaciones/practicas/correcciones/practica-01-antenas/`. Crea la carpeta de cada corrección cuando corresponda a esa actividad.

Si todavía no hay una configuración y funciona Python, guarda las asignaciones acordadas en un JSON fuera del curso. Este ejemplo conserva la carpeta de fuentes y deja la selección del mapa pendiente.

```json
{"sources":["Material de clase"],"generated":["03-material-generado-ia"],"submissions":["04-evaluaciones"]}
```

```sh
python scripts/docencia.py init-project RUTA --language es --portable --spaces ESPACIOS.json --dry-run
python scripts/docencia.py init-project RUTA --language es --portable --spaces ESPACIOS.json
python scripts/docencia.py check-project RUTA
python scripts/docencia.py coherence-check RUTA
python scripts/docencia.py coherence-check RUTA --sync --scope "Material de clase"
```

La opción `--portable` conserva los nombres de las carpetas existentes y prepara las subcarpetas de las modalidades bajo la raíz de evaluaciones estándar. Guarda la configuración en la carpeta de gestión existente o crea `gestion-del-proyecto/` (en inglés, `project-management/`). En un curso ya configurado conserva sus asignaciones y su estructura. Si ese curso usa un esquema anterior, revisa cualquier cambio de rutas como una migración expresa. Desde otra carpeta, ejecuta `scripts/docencia.py` con la ruta absoluta del script y pasa la raíz del curso.

Ejecuta la escritura tras acordar la propuesta. Comprueba el código de salida, el JSON y las rutas creadas. Ante una salida vacía o un fallo, revisa el error y vuelve a leer el curso antes de reintentar. Una propuesta para `AGENTS.md` sigue pendiente aunque se hayan creado carpetas. Con `check-project` comprueba que la configuración se carga, que no faltan directorios y que las advertencias corresponden al estado real. Una selección del mapa aplazada devuelve `incomplete` con código 2. Puede ser un resultado esperado si la estructura está completa. Concilia las raíces acordadas con [la revisión de coherencia](COHERENCIA.md). El código 2 de `coherence-check` indica que hay materiales por revisar. Avisa siempre de los cambios detectados y de qué vas a revisar. Anticipa las demoras y acota el trabajo al encargo. Si falta Python, aplica los pasos siguientes y comprueba manualmente lo escrito.

## Iniciar con herramientas de archivos

El agente puede preparar la estructura y las asignaciones aunque Python falte o falle al ejecutarse:

1. Inspecciona la raíz con las herramientas de archivos. Si está vacía, aplica el [árbol portable en español o inglés](PROYECTO-DOCENTE.md) completo, incluidas todas las subcarpetas vacías, según el idioma de la petición o la preferencia del docente. Si hay originales o una configuración previa, conserva sus ubicaciones y ajustes. Haz únicamente las adiciones acordadas. Aplaza la migración y el inventario hasta que funcionen las utilidades.
2. Crea las carpetas acordadas con los nombres portables y las modalidades de evaluación que procedan. Para un curso sin configurar, escribe el siguiente ejemplo en `gestion-del-proyecto/proyecto-docente.json` en UTF-8 o reutiliza la carpeta de gestión existente. Ajusta las asignaciones a las rutas acordadas, relativas a la raíz del curso. Puedes referenciar carpetas originales con sus nombres exactos y omitir `notes` si ese espacio no se ha acordado. Para inglés, usa las rutas del árbol inglés para los espacios nuevos y guarda el archivo en `project-management/` si la gestión es nueva. Guarda el idioma de las carpetas en `naming.language` y el de conversación en `languages.conversation` de forma independiente. Añade `languages.materials` si el docente fija un idioma para los materiales. Si mantienes una estructura personalizada, sustituye el valor de `layout` por `custom`. El ejemplo deja pendiente la selección de fuentes de la wiki.

   ```json
   {
     "schema_version": 1,
     "structure": "curso-v4",
     "layout": "numbered",
     "spaces": {
       "sources": ["01-material-docente"],
       "generated": ["03-material-generado-ia"],
       "submissions": ["04-evaluaciones"],
       "notes": ["05-anotaciones"]
     },
     "sources": {"selected": false, "include": [], "exclude": []},
     "map": null,
     "languages": {"conversation": "es"},
     "naming": {"language": "es", "charset": "ascii", "style": "kebab-case", "numbered_roots": true}
   }
   ```

3. Si falta, crea automáticamente `AGENTS.md` en la raíz, sin pedir otra confirmación, con las asignaciones, los criterios de privacidad y la consulta de las instrucciones del plugin para cada flujo. Incluye la confirmación previa de traslados y la selección explícita de fuentes del mapa. Conserva el contenido que ya haya escrito el docente y consulta cualquier conflicto. La carpeta de gestión funcionará aunque quede visible.
4. Comprueba las carpetas y vuelve a leer los archivos escritos. Indica qué quedó preparado y deja para más adelante los comandos de inventario, traslado con registro y generación de PDF. Si el docente quiere recuperar esas funciones en Windows, consulta la [guía de recuperación](INSTALACION.md#si-python-falla-al-iniciar-en-windows).

For an English layout without a verified interpreter, follow the same file-based steps. Use `project-management/proyecto-docente.json` with English paths and set `naming.language` to `en`. Keep the conversation and material preferences independent. Keep source selection pending until the teacher authorises it. Preserve any existing course instructions and settings.

## Migración de un curso v4

Conserva las rutas existentes al actualizar. Antes de migrar verifica la copia de seguridad y detén otras escrituras. Prepara fuera del curso un JSON con pares completos relativos a su raíz. Incluye solo los documentos generados revisados y autorizados para actualizar rutas. Omite language en migraciones parciales que mantengan la convención anterior.

```json
{"moves":{"01 Material docente":"01-material-docente","01 Material docente/Teoria":"01-material-docente/teoria"},"documents":["AGENTS.md"]}
```

```sh
python -m docencia.relocate RUTA plan.json
python -m docencia.relocate RUTA plan.json --apply HUELLA_APROBADA
```

Muestra cada par y las dependencias al docente. Espera su aprobación expresa antes del segundo comando. El proceso comprueba la huella y conserva la identidad de los materiales. Si se interrumpe, conserva el diario privado y repite el segundo comando con la huella original. Ante conflictos, suspende y revisa antes de continuar. Para revertir, restaura la copia completa verificada. Comprueba enlaces relativos, menciones antiguas y reglas de AGENTS.md por separado. Regenera las vistas autorizadas, valida catálogo, mapa y CSV. No importes resultados automáticamente.

## English

Offer the numbered layout for new courses. Preview with `--language en`, then add `--apply` after approval. Use lowercase ASCII, hyphens, two-digit ordinals and ISO dates for new descriptive names. Preserve originals, technical filenames, frozen references and normal spelling in documents. For an existing v4 course verify a backup and stop concurrent writes. Use the JSON format above with course-relative paths and reviewed generated documents only. Preview all moves and request explicit approval before applying the printed digest. Resume interrupted operations with the original digest or restore the complete backup. Check links, instructions, catalogue, authorised map views and grades. Never import grades automatically.

En cursos portables, si la actividad tiene número y título, usa `docencia.portable.activity_name(tipo, numero, titulo_breve)` para la carpeta nueva. Ejemplo: `practica-04-antenas`. Conserva las rutas existentes salvo migración aprobada.
For numbered activities with titles, use `activity_name(kind, number, short_title)` for new folders, e.g. `lab-04-antennas`. Preserve existing paths unless a migration is approved.

## Diagnóstico de raíz y traslado privado de conjuntos heredados

Después de adaptar, revisar también lo que sigue sin asignar. Estar fuera del mapa no resuelve el destino de un material. Con Python disponible, desde el plugin ejecutar:

```sh
python scripts/private_sets.py CURSO
```

El diagnóstico solo cuenta indicios por elemento de la raíz, mediante nombres y metadatos. Omite los nombres originales. Los grupos son temporales. Las sugerencias indican espacios candidatos. Confirmar la finalidad con el profesor antes de concretar destinos. Tratar por separado los pendientes desconocidos o inaccesibles. No abrir expedientes para clasificarlos.

| Indicio | Propuesta que debe confirmar el profesor |
| --- | --- |
| Enunciados y recursos | Unidad correspondiente de 01 mediante la vía docente habitual |
| Soluciones y bancos de talleres | Área privada de prácticas en 04, separando soluciones y bancos |
| Bancos de la prueba final y modelos oficiales | Área de exámenes en 04, separados por prueba y convocatoria |
| Resultados y revisiones | Correcciones de la modalidad y convocatoria correspondiente |
| Informes sueltos | Si son académicos individuales, alumnado de 02. Si son de corrección, 04 |
| Históricos | 07 si se retiran del uso, manteniendo las evaluaciones privadas en 04 |

Para un esquema personalizado usar los destinos acordados. Nunca ampliar la selección de la wiki para resolver un pendiente. Las carpetas por sí solas no restringen el acceso.

### Una autorización por par

Solo para originales sin catalogar ni asignar que deban pasar a una **raíz de evaluaciones configurada**. Este procedimiento no cambia las reglas de migración docente. Requiere un curso configurado, padres existentes y un mismo volumen. Utilizar una ubicación reservada, con copia de seguridad y sin otros editores o sincronizaciones en curso.

```sh
python scripts/private_sets.py CURSO "Talleres/Examen final" "04-evaluaciones/examenes/final"
python scripts/private_sets.py CURSO "Talleres/Examen final" "04-evaluaciones/examenes/final" --approve HUELLA
```

El primer comando coteja el conjunto y muestra el par exacto, contenido inmediato, huella, dependencias y enlaces en una vista privada. Puede incluir nombres sensibles. Mostrar al profesor solo en un entorno autorizado. La huella identifica la propuesta y no sustituye al consentimiento. Esperar la autorización expresa de ese par antes del segundo comando. Para aceptar parcialmente, ejecutar solo los pares aprobados. Tras separar una unidad, volver a inventariar el contenido restante y presentar el nuevo par antes de mover el contenedor. No extraer ficheros que pertenezcan a un conjunto.

Conservar juntos el banco, el manifiesto `*_manifest.json`, los GIFT y todos los PDF, incluidas variantes por idioma. Resolver `input`, `versions[].gift_path` y `versions[].pdf_path` desde una única base por manifiesto. Si varias encajan, pedir aclaración y usar `--base` con una carpeta relativa al conjunto en ambos comandos. No admitir dependencias externas. Si hay dependencias compartidas, ampliar el conjunto o preparar otro plan.

Comparar enlaces Markdown locales en los documentos trasladados y en AGENTS, índices y guías de raíz o antecesores. Revisar aparte anclas, HTML, documentos de otras ramas y formatos binarios. Las roturas previas quedan registradas. Las nuevas bloquean el traslado. Para una skill ausente, comparar activación, entradas, salidas, permisos y ejemplos con el catálogo vigente antes de sugerir una equivalencia. Si no se acredita, dejar pendiente. Consultar antes de editar instrucciones. El traslado no reescribe los originales.

La herramienta bloquea escrituras concurrentes del catálogo, compara identidades, permisos, contenido y destinos y utiliza un renombrado sin reemplazo. Guarda el diario privado `private-HUELLA.json` en gestión, fuera del catálogo. Tras una interrupción repetir el mismo par y huella. Si la carpeta ya cambió de lugar se comprueba su integridad antes de cerrar. Ante discrepancias detenerse y revisar el diario, sin borrar ni repetir a ciegas. El bloqueo no controla editores externos ni garantiza permisos de una nube.

### English quick guide

Run `python scripts/private_sets.py COURSE` for anonymised metadata hints. Keep teaching resources in 01, individual records in 02, and workshop banks, final quiz sets and grading reports separately in the appropriate private areas of 04. Preview one exact pair with `python scripts/private_sets.py COURSE "Legacy/Final" "04-assessments/exams/final"`. Review dependencies and local Markdown links privately. Ask about ambiguous bases and missing skills. Only after explicit approval repeat with `--approve HASH`. Resume with the same arguments. Preview the remaining contents again after any partial move. Never edit instructions without permission.
