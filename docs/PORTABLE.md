# Nombres y migración / Portable courses

Para cursos nuevos ofrece el [árbol numerado](PROYECTO-DOCENTE.md) en el idioma del curso. Desde la raíz del plugin usa el intérprete preparado. Para ejecutar desde otra carpeta incluye la raíz del paquete en PYTHONPATH. El primer comando solo muestra la propuesta. Añade `--apply` tras acordarla. Usa `en` para inglés.

```sh
python -m docencia.portable RUTA --language es
python -m docencia.portable --name "Práctica 1" --extension pdf
```

Usa `docencia.portable.portable_name` para nuevas rutas descriptivas. Emplea minúsculas ASCII, guiones, dos dígitos para ordinales y fechas AAAA-MM-DD. Comprueba colisiones y longitud total según el destino. Conserva la ortografía en los documentos, los originales, nombres técnicos, identificadores y referencias congeladas. Consulta [evaluaciones](ASSESSMENTS.md).

## Adaptar una carpeta con materiales

Antes de aplicar la estructura, acuerda si se conservarán los materiales donde están o si se preparará una [propuesta de reorganización](PROYECTO-DOCENTE.md#elegir-cómo-organizar-las-carpetas). Para las rutas nuevas sigue el árbol portable en el idioma acordado y elige las modalidades de evaluación que correspondan. Por ejemplo, si el docente conserva `Material de clase/`, asígnala a `sources` y crea `03-material-generado-ia/` y `04-evaluaciones/` si están acordadas y faltan. Para una práctica 1 titulada Antenas, la corrección se guardaría en `04-evaluaciones/practicas/correcciones/practica-01-antenas/`. Crea la carpeta de cada corrección cuando corresponda a esa actividad.

Si todavía no hay una configuración y funciona Python, guarda las asignaciones acordadas en un JSON fuera del curso. Este ejemplo conserva la carpeta de fuentes y deja la selección del mapa pendiente.

```json
{"sources":["Material de clase"],"generated":["03-material-generado-ia"],"submissions":["04-evaluaciones"]}
```

```sh
python scripts/docencia.py init-project RUTA --language es --portable --spaces ESPACIOS.json --dry-run
python scripts/docencia.py init-project RUTA --language es --portable --spaces ESPACIOS.json
python scripts/docencia.py check-project RUTA
python scripts/docencia.py catalog-sync RUTA --scope "Material de clase"
```

La opción `--portable` conserva los nombres de las carpetas existentes y prepara las subcarpetas de las modalidades bajo la raíz de evaluaciones estándar. Guarda la configuración en la carpeta de gestión existente o crea `gestion-del-proyecto/` (en inglés, `project-management/`). En un curso ya configurado conserva sus asignaciones y su estructura. Si ese curso usa un esquema anterior, revisa cualquier cambio de rutas como una migración expresa. Desde otra carpeta, ejecuta `scripts/docencia.py` con la ruta absoluta del script y pasa la raíz del curso.

Ejecuta la escritura tras acordar la propuesta. Comprueba el código de salida, el JSON y las rutas creadas. Ante una salida vacía o un fallo, revisa el error y vuelve a leer el curso antes de reintentar. Una propuesta para `AGENTS.md` sigue pendiente aunque se hayan creado carpetas. Con `check-project` comprueba que la configuración se carga, que no faltan directorios y que las advertencias corresponden al estado real. Una selección del mapa aplazada devuelve `incomplete` con código 2. Puede ser un resultado esperado si la estructura está completa. Concilia las raíces acordadas con `catalog-sync`, revisa sus incidencias y comunica lo que queda pendiente. Si falta Python, aplica los pasos siguientes y comprueba manualmente lo escrito.

## Iniciar con herramientas de archivos

El agente puede preparar la estructura y las asignaciones aunque Python falte o falle al ejecutarse:

1. Inspecciona la raíz con las herramientas de archivos. Presenta el [árbol portable en español o inglés](PROYECTO-DOCENTE.md) y acuerda el idioma, las rutas y el alcance con el docente. Si hay originales o una configuración previa, conserva sus ubicaciones y ajustes. Haz únicamente las adiciones acordadas. Aplaza la migración y el inventario hasta que funcionen las utilidades.
2. Crea las carpetas acordadas con los nombres portables y las modalidades de evaluación que procedan. Para un curso sin configurar, escribe el siguiente ejemplo en `gestion-del-proyecto/proyecto-docente.json` en UTF-8 o reutiliza la carpeta de gestión existente. Ajusta las asignaciones a las rutas acordadas, relativas a la raíz del curso. Puedes referenciar carpetas originales con sus nombres exactos y omitir `notes` si ese espacio no se ha acordado. Para inglés, usa las rutas del árbol inglés para los espacios nuevos y guarda el archivo en `project-management/` si la gestión es nueva. Cambia `languages.conversation` y `naming.language` a `en`. Añade `languages.materials` si el docente fija un idioma para los materiales. El ejemplo deja pendiente la selección de fuentes de la wiki.

   ```json
   {
     "schema_version": 1,
     "structure": "curso-v4",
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

3. Prepara `AGENTS.md` con las asignaciones, los criterios de privacidad y la consulta de las instrucciones del plugin para cada flujo. Incluye la confirmación previa de traslados y la selección explícita de fuentes del mapa. Conserva el contenido que ya haya escrito el docente y consulta cualquier conflicto. La carpeta de gestión funcionará aunque quede visible.
4. Comprueba las carpetas y vuelve a leer los archivos escritos. Indica qué quedó preparado y deja para más adelante los comandos de inventario, traslado con registro y generación de PDF. Si el docente quiere recuperar esas funciones en Windows, consulta la [guía de recuperación](INSTALACION.md#si-python-falla-al-iniciar-en-windows).

For an English course without a verified interpreter, follow the same file-based steps. Use the English tree, write `project-management/proyecto-docente.json` with the corresponding English paths, and set both language fields shown above to `en`. Keep source selection pending until the teacher authorises it. Preserve any existing course instructions and settings.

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
