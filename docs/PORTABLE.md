# Nombres y migración / Portable courses

Para cursos nuevos ofrece el [árbol numerado](PROYECTO-DOCENTE.md) en el idioma del curso. Desde la raíz del plugin usa el intérprete preparado. Para ejecutar desde otra carpeta incluye la raíz del paquete en PYTHONPATH. El primer comando solo muestra la propuesta. Añade `--apply` tras acordarla. Usa `en` para inglés.

```sh
python -m docencia.portable RUTA --language es
python -m docencia.portable --name "Práctica 1" --extension pdf
```

Usa `docencia.portable.portable_name` para nuevas rutas descriptivas. Emplea minúsculas ASCII, guiones, dos dígitos para ordinales y fechas AAAA-MM-DD. Comprueba colisiones y longitud total según el destino. Conserva la ortografía en los documentos, los originales, nombres técnicos, identificadores y referencias congeladas. Consulta [evaluaciones](ASSESSMENTS.md).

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
