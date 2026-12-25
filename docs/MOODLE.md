# Actividades, cuestionarios y feedback en Moodle

¿Usas Canvas, Brightspace, Blackboard Learn Ultra u otro campus? Consulta las
[equivalencias para otros LMS](OTROS-LMS.md) antes de elegir un archivo o formato.

El plugin prepara archivos para dos recorridos docentes:

- **Actividades:** enunciado y criterios → entregas descargadas → corrección con
  evidencias → CSV para importar notas y feedback.
- **Cuestionarios:** bancos GIFT → modelos impresos y manifiesto → cuestionarios
  ofuscados → puntuación de Moodle → comentarios de mejora.

El profesor realiza todas las operaciones en Moodle. El asistente prepara y comprueba archivos locales y guía al profesor paso a paso. Las comprobaciones locales no acreditan una importación real.

## Acompañamiento en Moodle

Aplicar esta guía al preparar los modelos, recuperar resultados y devolver comentarios. Ofrecer únicamente orientación. No iniciar acciones en Moodle ni proponer hacerlas en lugar del profesor.

1. Identificar con el profesor el curso, el modelo y el último paso completado. Reutilizar la información disponible.
2. Dar una sola instrucción concreta. Indicar el resultado esperado y esperar a que el docente confirme qué ve antes de continuar. Por ejemplo, «En el banco de preguntas del curso, abre Importar. ¿Ves el formato GIFT?» / “Open Import in the course question bank. Do you see the GIFT format?”
3. Si la interfaz difiere, pedir las opciones visibles o una captura sin datos personales. Si hay dudas sobre el resultado, comprobar con el profesor qué ocurrió antes de sugerir repetir una operación que podría haberse completado.
4. No pedir contraseñas, códigos ni cookies. Usar solo los datos necesarios y mantenerlos fuera de la wiki. Al cerrar, distinguir por modelo las comprobaciones locales, lo que confirmó el profesor en Moodle y lo pendiente.

## Entregas de actividades

Descargar las entregas y la hoja de calificaciones correspondientes a la actividad
y convocatoria. Guardar los originales en
`Entregas/<actividad>/<convocatoria>/recibidos/`, con la identificación
explícita correspondiente. La hoja sin conexión usa `correccion/` del lote. En el [libro acumulativo](CALIFICACIONES.md#libro-acumulativo), usar solo la cabecera de la plantilla Excel y el listado oficial independiente. Importar preferentemente el CSV de la actividad de `Correcciones/<actividad>/`. Comprobar la nota y el comentario, ignorar las demás columnas y revisar el párrafo numerado. El lote queda fuera
de la wiki.

La corrección usa el enunciado aplicado, la rúbrica y la guía o resolución
disponibles. El registro `actividad.json` permite comprobar su versión. Cada
puntuación se sustenta en evidencias de la entrega; una solución orientativa no
excluye respuestas alternativas válidas. Si faltan criterios suficientes,
proponerlos al profesor antes de asignar notas definitivas.

Elegir explícitamente una de estas vías según la tarea y el método configurados:

| Vía | Identificación y revisión |
| --- | --- |
| Hoja de calificación sin conexión de una tarea | Conservar su identificador de participante, que no es el ID de usuario. Comprobar que la tarea admite esta vía. |
| CSV del libro de calificaciones | Seleccionar el identificador y el elemento de calificación correctos; revisar las consecuencias de importar notas y comentarios. |

La [documentación de tareas de Moodle](https://docs.moodle.org/en/Using_Assignment)
indica que la carga de una hoja de calificación sin conexión no se admite con
rúbricas o guías de evaluación nativas. Una rúbrica local usada para revisar
entregas es un documento de criterios; no activa por sí sola ese método de
calificación avanzada en Moodle. Si la tarea lo tiene activado, comprobar un
procedimiento compatible con el profesor. No cambiar el método ni pasar al libro
de calificaciones automáticamente.

La utilidad `export-grades` recibe la evaluación estructurada, el archivo Moodle
y un perfil de columnas. Conserva filas, identificadores y columnas ajenas;
actualiza la nota y el comentario de los casos evaluados, y registra los valores
anteriores, los nuevos y su justificación. El
[contrato de calificaciones](CALIFICACIONES.md) detalla las entradas y salidas.

Duplicados, correspondencias ambiguas o datos obligatorios inconsistentes
bloquean la exportación. Un trabajo ausente, ilegible o pendiente no se convierte
automáticamente en cero. Para grupos, aportar la relación explícita de miembros
y la regla de nota común o individual. No emparejar por semejanza de nombres.
Antes de importar, revisar los cambios y los casos pendientes en una muestra.

## Importar notas y comentarios en el libro

1. En el curso, abre **Calificaciones → Importar → Archivo CSV**. Adjunta el CSV y selecciona su codificación y separador. Para un archivo UTF-8 separado por comas, elige **UTF-8** y **Coma**. Mantén el formato decimal comprobado para tu instancia. El separador de columnas y el separador decimal se configuran o interpretan por separado.
2. Pulsa **Subir calificaciones** para abrir la vista previa. Debajo de la tabla, busca **Identificar al usuario por**. En **Mapa desde**, elige la columna del CSV, normalmente **Dirección de correo**. En **Mapa a**, elige **Dirección de correo** como campo del perfil (`useremail`). El destino preseleccionado puede ser **ID de usuario**, que se refiere al identificador interno de Moodle.
3. En **Mapeos de ítems de calificación**, asigna cada columna de nota, normalmente **(Real)**, a la actividad existente. Asigna su columna de comentario, normalmente **(Retroalimentación)**, a **Retroalimentación para** esa misma actividad. Deja en **Ignorar** los campos ajenos, incluidos los totales. La columna de correo ya identifica a la persona en el bloque anterior. Mapear la nota y el comentario juntos evita que la importación del comentario borre la nota asociada.
4. Revisa ambas asignaciones para cada actividad y pulsa **Subir calificaciones** al final del formulario. Comprueba el mensaje de éxito y revisa notas y comentarios representativos en el libro. Importar al libro equivale a editar las notas manualmente y puede impedir editarlas desde la página de entregas.

Si Moodle dice que no encuentra un usuario «con id de» y muestra su correo,
pulsa **Continuar** para iniciar una carga nueva y revisa **Mapa a** bajo la
vista previa. Si el destino ya es correo, comprueba el valor exacto y su
unicidad en una exportación reciente del mismo curso.
[Documentación de importación de calificaciones](https://docs.moodle.org/en/Grade_import).

## Cuestionarios en papel y cuestionarios ofuscados

GIFT es un formato de texto para preguntas de Moodle; no es el formato de imagen GIF. Un GIFT ofuscado reduce el contenido visible a números de pregunta y etiquetas de respuesta. El archivo único `docente/moodle.gift` reúne todos los modelos, cada uno en su categoría. En inglés se guarda en `instructor/` y con salida plana en la raíz del lote. El archivo contiene claves y pesos necesarios para corregir: conservarlo como material docente.

## Preparar y comprobar los modelos

Generar papel, solucionario y GIFT desde la misma selección ordenada mediante
`build-cuestionarios --layout curso-v4` en cursos nuevos. Se puede combinar el [catálogo de bancos](BANCOS.md) por materiales,
actividades y dificultad tras acordar el reparto. Conservar `manifest.json`,
los bancos utilizados congelados y sus metadatos en la subcarpeta `_datos_internos/`.
Los documentos imprimibles están en `alumnado/`; no mover sus archivos a mano.
Si después se corrige un banco
de trabajo, no sustituir el snapshot del cuestionario aplicado.

Revisar todos los modelos antes de imprimir. La pregunta 1 y la opción A del papel deben corresponder a la pregunta 1 y opción A de Moodle, aunque la correcta sea C. Verdadero/falso se representa como dos opciones de selección única, respetando su posición. Las numéricas conservan campo numérico y tolerancia. Emparejamiento no se usa en el flujo ofuscado de esta versión.

## Preparar Moodle por modelo

Aplicar el [acompañamiento](#acompañamiento-en-moodle) una acción por turno. Desglosar cada apartado en los pasos que necesite el profesor. Los rótulos varían entre versiones. Si ya hay modelos, reutilizar la edición que se imprimió.

1. **Identificar el lote.** Mostrar título, modelo impreso, ID, GIFT ofuscado, categoría exacta, número de preguntas y referencias del manifiesto. Por ejemplo, para Modelo 01 con ID A, `moodle.gift` y `A-P001`, `A-P002`… No deducir la correspondencia por orden de carpetas. Comparar con el PDF realmente impreso. Usar la [comprobación local](#comprobación-local-del-orden).
2. **Elegir el banco del curso.** Abrir el curso correcto y localizar **Más → Banco de preguntas** o **Bancos de preguntas**. Elegir el banco de destino y comprobar si ya existen las categorías de los modelos. Si contiene preguntas, comprobar si es el mismo lote antes de continuar. No duplicar, reemplazar ni borrar a ciegas.
3. **Importar una sola vez.** Desde el banco elegir **Importar → Formato GIFT**. Activar **Obtener categoría del archivo** si está disponible. Comprobar el contexto del curso. Si no se pueden respetar las categorías del archivo, detenerse para evitar mezclar los modelos. Elegir UTF-8 y error ante calificaciones incompatibles si se ofrece. Adjuntar únicamente `moodle.gift` con todos los modelos. Confirmar destino y archivo antes de pulsar **Importar**. Revisar errores, recuento y referencias en cada categoría resultante. No aceptar redondeos de pesos sin revisar.
4. **Crear una actividad oculta por modelo.** Activar edición, seleccionar **Añadir una actividad o recurso → Cuestionario** y titular con cuestionario y modelo. Mantenerla oculta. Acordar acceso por modelo o grupo, disponibilidad, duración, intentos y nota máxima. En **Comportamiento de las preguntas** desactivar barajar dentro de las preguntas. Comprobar también las opciones de cada pregunta. En **Opciones de revisión** impedir que se revelen soluciones, corrección o comentarios durante el periodo reservado. Guardar y comprobar.
5. **Añadir preguntas fijas.** Abrir **Preguntas → Agregar → Del banco de preguntas**. Filtrar solo la categoría de ese modelo, sin subcategorías. Ordenar por **nombre** ascendente (referencia interna), nunca por enunciado, fecha ni ID de base de datos. Seleccionar las referencias exactas, comprobando todas las páginas. No añadir preguntas aleatorias. Si no se puede ordenar, añadir una a una siguiendo el manifiesto.
6. **Comprobar el orden resultante.** En la actividad desmarcar **Barajar** en cada sección. Verificar todas las posiciones de principio a fin, incluidos los cambios de página. El orden al marcar las casillas del banco no garantiza el orden de inserción. Recolocar las referencias discordantes con los controles de movimiento y volver a comprobar. Ante intentos reales existentes, detenerse y consultar al docente sin borrar intentos ni alterar la prueba.
7. **Comparar con el papel.** En vista previa y, cuando sea posible, vista de estudiante de prueba, contrastar cada número, tipo y etiqueta en orden. `A-P002` debe ocupar el puesto 2 y mostrar «Pregunta 02». Las letras A, B… deben mantener el orden impreso incluso cuando la correcta sea B. Verificar selección única, múltiple, verdadero/falso como dos opciones y numéricas sin letras. Revisar pesos, tolerancias, puntos por pregunta, escala y [penalizaciones efectivas](PUNTUACION-CUESTIONARIOS.md) con casos de prueba sin intentos reales. Comprobar que no aparecen textos reservados. Si falla, indicar al profesor cómo corregirlo con el cuestionario oculto y repetir la comparación completa.
8. **Habilitar por separado.** Repetir los pasos 4 a 7 por modelo sin volver a importar el archivo. Resumir qué se comprobó y qué falta. Indicar al profesor cómo hacerlo visible solo tras verificar su correspondencia, sus destinatarios y su ventana de acceso. Nunca entregar el GIFT, las claves ni el manifiesto al alumnado.

### Comprobación local del orden

El agente puede ejecutar desde el plugin, con las rutas del curso y los ID reales:

```sh
python scripts/docencia.py check-moodle RUTA/manifest.json --model A
python scripts/docencia.py check-moodle RUTA/manifest.json --model A --order A-P001 A-P002 A-P003
```

El primer comando coteja el banco congelado, el manifiesto y el GIFT generado y muestra las posiciones esperadas. Para el segundo, transcribir las referencias **tal como aparecen en la actividad**, sin ordenarlas ni copiarlas de la salida esperada. El ejemplo corresponde a tres preguntas. Comparar cada diferencia por posición. Sin secuencia observada, `order_checked` queda en falso. Ninguno accede a Moodle, comprueba el PDF ni verifica las opciones de mezcla. Sin Python, cotejar manualmente la lista completa con el manifiesto y dejar constancia de los límites.

La ofuscación no garantiza por sí sola ausencia de consultas externas. Su función aquí es mantener la correspondencia papel–respuesta y limitar el contenido mostrado en la pantalla.

## Exportar los resultados

Volver a ofrecer el [acompañamiento](#acompañamiento-en-moodle). Si existen exportaciones vigentes, empezar por verificarlas. Para cada actividad del modelo:

1. Abrir **Cuestionario → Resultados → Calificaciones** y mostrar puntos por pregunta. Acordar filtro de participantes, intentos y estado. Descargar CSV. Si hay varios intentos, comprobar cuál usó Moodle para calcular la nota. No tratar una media de intentos como si fuese un intento individual.
2. Si se solicitan opciones elegidas, descargar también **Resultados → Respuestas**. Vincular por estudiante, modelo e intento verificado. Evitar exportar soluciones y detalles innecesarios.
3. En **Calificaciones → Exportar**, elegir el libro del curso y los elementos exactos, con nota real y retroalimentación. Conservar la copia original privada. Comprobar escala y precisión. Si faltan columnas o la nota está redondeada de forma que la reimportación pueda cambiarla, resolverlo antes de importar.

Obtener un CSV que permita identificar de forma inequívoca a cada estudiante, el modelo aplicado, el estado del intento y las puntuaciones por pregunta. Conservar también las respuestas elegidas si se solicita feedback detallado. El CSV del libro de calificaciones puede no contener el detalle por pregunta necesario: comprobarlo antes de procesar.

Una nota global no permite determinar qué conceptos necesita repasar el estudiante.
Si el destino del feedback es el libro de calificaciones, exportarlo además y
cruzarlo explícitamente con el detalle del cuestionario. Aportarlo mediante
`--gradebook` no sustituye los resultados detallados de `--input`.

Si el CSV de un cuestionario no incluye modelo, añadirlo explícitamente en una copia de trabajo a partir del cuestionario cuya correspondencia con el manifiesto se haya comprobado. No inferirlo por parecido del nombre ni mezclar modelos antes de resolver esa correspondencia.

Usar identificadores institucionales estables como texto y preservar ceros iniciales. No usar nombres como clave si existe un identificador fiable. Conservar el archivo original y documentar separador, codificación y escala de cada columna. La herramienta admite coma, punto y coma y tabulador; un decimal no debe confundirse con el separador CSV.

## Configurar el procesamiento

El JSON de configuración describe los encabezados reales. Este ejemplo sintético corresponde a un cuestionario de dos preguntas con un punto máximo por pregunta:

```json
{
  "schema_version": 1,
  "identifier_column": "id_estudiante",
  "model_column": "modelo",
  "status_column": "estado",
  "feedback_column": "comentarios",
  "absent_values": ["No presentado"],
  "blank_values": ["Sin respuesta"],
  "question_columns": {"1": "P1", "2": "P2"},
  "max_scores": {"1": 1, "2": 1},
  "feedback_priority": {
    "max_concepts": 3,
    "marked_threshold": 0.5,
    "min_evidence": 2
  },
  "delimiter": ";"
}
```

Adaptar encabezados y máximos a la exportación real. `blank_values` contiene tokens que el profesor declara como respuesta en blanco; no incluir una celda vacía sin haber comprobado su significado. `absent_values` se aplica al estado del intento. Una columna ausente es un error de datos, no una respuesta fallada.

Los mapas `question_columns`, `max_scores` y `answer_columns` pueden configurarse por modelo dentro de `models`; los mapas de un modelo sustituyen a los generales. Los identificadores de modelo deben ser exactamente los del manifiesto. Véase [CONTRATOS](CONTRATOS.md) para el formato vigente.

## Generar y revisar el feedback

Ejecutar `build-feedback` con el manifiesto oficial, los CSV y la configuración. Leer primero el informe: identificadores ausentes, duplicados, modelos desconocidos, columnas faltantes o notas incompatibles bloquean la exportación. Resolverlos en la fuente o en la configuración y repetir. No escoger una entrega duplicada ni convertir un dato faltante en cero automáticamente.

El modo normal prioriza hasta tres conceptos según la proporción de puntos
perdidos y la cantidad de evidencias. Con los valores predeterminados, menos del
50 % en un concepto con al menos dos preguntas indica una dificultad acusada;
un fallo aislado se presenta como aspecto a revisar. Se puede ajustar el objeto
`feedback_priority` del perfil. No atribuir una causa específica al error sin
evidencia.

Las orientaciones proceden de los metadatos y solo recomiendan materiales
accesibles al estudiante. No reproducen preguntas reservadas, letras correctas
ni enlaces a soluciones o rúbricas docentes. Si faltan conceptos u orientaciones,
declarar la limitación en lugar de inventarlos.

Los no presentados mantienen feedback vacío. Las notas originales no cambian. Se generan CSV por modelo y un informe; el consolidado es opcional. Antes de importar, comprobar identificadores, conteo, acentos, columnas y casos representativos de cada estado. El modo detallado solo se usa si el profesor lo pide y la política de publicación de la evaluación lo permite.

## Reimportar comentarios

1. **Revisión docente.** Presentar recuentos, incidencias y ejemplos sin identificar estudiantes. Ofrecer ajustes, regenerar el CSV y repetir la revisión hasta que el profesor apruebe los comentarios. El profesor decide cuándo subir el archivo revisado.
2. **Preparar la copia de importación.** Para el libro, usar `build-feedback` con `--gradebook` y la configuración del elemento del modelo. Conservar los CSV completos en privado. Preparar una copia mínima con identificador estable, nota original vigente y comentario aprobado del mismo elemento. Excluir no presentados, casos sin detalle, filas sin cambios y comentarios vacíos. Detectar comentarios previos y consultar antes de sustituirlos. Si no queda ninguna fila, no cargar nada.
3. **Vista previa.** Seguir [la importación CSV](#importar-notas-y-comentarios-en-el-libro) con el protocolo de un paso por turno. Identificar a cada persona por el campo acordado. Asignar la nota original y la retroalimentación al mismo cuestionario del modelo, ignorar todo lo demás. Pedir al profesor que revise el modelo, el elemento, las correspondencias, el número de filas y el efecto de la sobrescritura antes de que confirme la importación en Moodle. Si no se garantiza conservar las notas, parar.
4. **Comprobación posterior.** Verificar el mensaje de Moodle y contrastar una exportación posterior con la copia previa por identificador para todo el elemento. Las notas deben coincidir, solo deben cambiar los comentarios aprobados. Comprobar la visibilidad prevista del feedback. Ante diferencias, detener los demás modelos, registrar la incidencia y proponer reparación sin restaurar automáticamente. Si no se pudo contrastar, declarar pendiente.

### Verificación local de comentarios

Para cada modelo, el agente contrasta el CSV mínimo revisado con el informe de `build-feedback --gradebook` y la exportación original. Usar los encabezados y el separador del perfil del libro. Ejemplo para A:

```sh
python scripts/docencia.py check-moodle-feedback --config perfil.json --report feedback-report.json --model A --before libro.csv --upload aprobados-A.csv
```

Antes de adjuntar, comprobar que el archivo es el aprobado (huella `upload_sha256`), revisar el número de comentarios previos que se sustituirían y confirmar el texto exacto con el profesor. Si el texto difiere del informe, comprobar cada cambio y su destinatario con el profesor para descartar cruces de comentarios. Solo para ajustes editoriales aprobados, añadir `--reviewed-edits`. La utilidad no acredita la aprobación ni verifica el destino en pantalla. Si el libro cambió, volver a generar los comentarios con la copia vigente. Tras importar, repetir el comando añadiendo `--after libro-posterior.csv` con las mismas columnas y filtros. Se compara por identificador el par nota y comentario de todas las filas del modelo, incluidas las ajenas a la carga. Cualquier diferencia, incluso de formato, requiere revisión. Sin las utilidades, comprobar manualmente los mismos datos.

Antes de importar, conservar una exportación reciente del libro de calificaciones y contrastar que las notas del CSV siguen vigentes. La documentación oficial advierte que importar feedback puede sobreescribir las notas vinculadas y recomienda incluir y mapear también la nota de la actividad. Por tanto, no asumir que mapear solo comentarios es inocuo: mantener la nota original sin recalcularla y comprobar el comportamiento de la instancia. Véase [importación de calificaciones](https://docs.moodle.org/en/Grade_import).

La importación al libro equivale a una edición manual de la calificación
(*override*): la documentación indica que una nota importada de una actividad
deja de poder editarse desde la página de entregas. Revisar esta consecuencia
antes de elegir la vía; no presentarla como equivalente a cargar la hoja de una
tarea.

Si la configuración del Moodle concreto no admite ese destino de feedback o exige otra exportación, detener esa parte y registrar la limitación. No asegurar compatibilidad solo porque el CSV sea válido. Un archivo generado no demuestra que se haya importado.

Referencias oficiales: [uso de tareas](https://docs.moodle.org/en/Using_Assignment),
[importar preguntas](https://docs.moodle.org/en/Import_questions), [añadir y ordenar preguntas](https://docs.moodle.org/en/Building_Quiz), [informe de calificaciones](https://docs.moodle.org/en/Quiz_grades_report), [informe de respuestas](https://docs.moodle.org/en/Quiz_responses_report), [formato GIFT](https://docs.moodle.org/en/GIFT_format),
[ajustes del cuestionario](https://docs.moodle.org/en/Quiz_settings) e
[importación de calificaciones](https://docs.moodle.org/en/Grade_import).

## Categorías de los modelos

Cada bloque de preguntas de `moodle.gift` comienza con una directiva como la del primer modelo:

```gift
$CATEGORY: $course$/top/RespuestasCuestionariosOffline/Talleres 5-8/Modelo 01
```

El título identifica el cuestionario y `Modelo 01`, `Modelo 02`… sus modelos.
El manifiesto guarda `name` y `moodle_category` en cada modelo, junto a su ID,
archivos, preguntas originales, opciones, pesos y tolerancias. Los IDs técnicos
A, B… siguen identificando archivos y cruces de resultados; el nombre visible
se muestra en el PDF y en la categoría. El LEEME explica ambas correspondencias.

En el segundo bloque la ruta termina en `Modelo 02` y las referencias comienzan por `B-P001`. Todos los modelos comparten la ruta `files.gift` del manifiesto. Para lotes anteriores con rutas distintas, respetar los archivos indicados. Comprobar el árbol
`RespuestasCuestionariosOffline → título → Modelo 01` y el recuento; crear después
el cuestionario con las preguntas de ese modelo en su orden, sin barajar opciones.
Importar preguntas no crea ni configura la actividad cuestionario.
Los títulos GIFT internos conservan el ID de modelo para evitar colisiones; el
texto visible continúa siendo «Pregunta 01», «Respuesta A», etc.

## Comprobar cuestionarios heredados sin modificar los originales

Los manifiestos antiguos con `input` y `versions` carecen de copia congelada verificable. El adaptador solo construye una vista en memoria. Nunca regenera modelos ni convierte un banco editable en prueba de distribución. Trabajar en privado desde la raíz del plugin. Sustituir las rutas y el identificador de ejemplo por los reales.

### Lectura y diagnóstico

```sh
python scripts/docencia.py validate-bank CONJUNTO/banco.gift --legacy-html
python scripts/docencia.py check-moodle CONJUNTO/demo_manifest.json --legacy-base CONJUNTO --model v01
```

Ambas operaciones son de lectura. El segundo comando devuelve `unverified` y código 1 si todo concuerda pero falta evidencia. Examinar `legacy.required`, `legacy.sha256`, la categoría y las posiciones. Un error de lectura o una discrepancia también devuelve código 1. Consultar el estado y el mensaje. La opción de HTML heredado se limita a este diagnóstico y al lector histórico. La validación ordinaria sigue siendo estricta.

- Para cada conjunto elegir la raíz desde la que se resuelven a la vez el banco, el GIFT y los PDF. Debe contener también el manifiesto. No buscar coincidencias por nombre en otros conjuntos. Si hay duda, pedir confirmación de la base. No se admiten rutas externas, enlaces ni recorridos ascendentes.
- Usar `version_slug` como modelo, también en el CSV. Comprobar todas las categorías del GIFT compartido. Cada una reinicia la numeración. En verdadero/falso comparar por etiqueta y mantener el orden observado, incluso B antes de A. Contrastar las opciones **y su orden** en la vista previa de Moodle y en el papel. Los títulos por sí solos no identifican una categoría.
- Comparar con las copias distribuidas, el GIFT realmente importado y el banco de la fecha de emisión. Revisar textos, índices, signos, pesos, tolerancias, correspondencia de idiomas y modelos. El programa comprueba las referencias, la cabecera PDF y los bytes mediante huellas. No interpreta visualmente los PDF ni consulta Moodle. Si solo queda un banco editable sin corroboración, detenerse. Si faltan archivos, recuperar copias acreditadas en un conjunto separado, manteniendo las rutas relativas.
- Registrar en un JSON privado externo al conjunto las huellas SHA-256 de las copias contrastadas y una declaración concreta de procedencia. No copiar las huellas actuales del diagnóstico como si probasen el origen. Conservar la evidencia independiente. El programa comprueba coincidencias, no puede autenticar la declaración del docente.

Ejemplo abreviado de `evidencia.json`. Sustituir cada valor de muestra por los 64 caracteres hexadecimales correspondientes. Incluir **todos** los archivos referenciados, una vez por ruta, aunque se comparta un GIFT. Añadir los PDF de otros idiomas por modelo en `extra_pdfs` y en `sha256`. Omitir `extra_pdfs` si no procede. El idioma es el del modelo de referencia.

```json
{
  "language": "es",
  "attestation": "Se cotejaron los modelos entregados y la importación con el archivo de la convocatoria y su banco de origen.",
  "sha256": {
    "demo_manifest.json": "<huella>",
    "banco.gift": "<huella>",
    "ofuscado.gift": "<huella>",
    "v01.pdf": "<huella>",
    "v01-en.pdf": "<huella>"
  },
  "extra_pdfs": {"v01": ["v01-en.pdf"]}
}
```

### Contraste y comentarios

```sh
python scripts/docencia.py check-moodle CONJUNTO/demo_manifest.json --legacy-base CONJUNTO --legacy-evidence evidencia.json --model v01 --order "Pregunta 01" "Pregunta 02"
python scripts/docencia.py build-feedback CONJUNTO/demo_manifest.json --legacy-base CONJUNTO --legacy-evidence evidencia.json --input resultados.csv --config perfil.json --output SALIDA_PRIVADA
```

El primer ejemplo supone dos posiciones. Sustituirlas por **todo** el orden observado en el cuestionario, respetando ceros iniciales. Sin `--order`, `order_checked` queda desactivado. Repetir por modelo. `moodle_verified` siempre es falso. Ninguna comprobación local acredita la configuración remota.

El segundo comando escribe en una carpeta nueva de corrección fuera del conjunto, dentro de evaluaciones si hay curso configurado. No usarlo para una consulta exclusivamente de lectura. El perfil habitual debe identificar las columnas reales, máximos y modelos. Añadir `--detailed` solo si se solicitaron comentarios por opción y hay columnas `answer_columns` con las letras seleccionadas. No se deducen conceptos de un nombre de taller. Sin metadatos pedagógicos los comentarios generales son limitados. Revisar el informe privado y el CSV antes de cualquier importación manual. Una incidencia puede producir un informe de bloqueo sin CSV.

### Archived quizzes in English

Use the same commands with the actual base directory, model slug and observed titles. The first two commands are read-only. An unverified audit cannot authorise feedback. Independently compare the issued PDFs, imported GIFT, historical bank and manifest. Record their hashes, language and provenance in a separate evidence file. Include additional PDFs by model. Hashes of current editable files alone do not prove what students received. Review every category and option order in Moodle. Feedback writes separate private files and never changes grades or uploads results.
