# Historial

## 0.37.1

- Las instrucciones de curso dan preferencia en Codex a la copia instalada y habilitada de Asistente docente. Cada habilidad usa los scripts y referencias de su propia versión. Se respeta la selección del anfitrión y la petición expresa de probar otra copia.
- Al adaptar un curso, se conserva la regla manual conocida y se pide aclaración ante preferencias en conflicto. Los cambios en instrucciones existentes requieren revisión y aprobación.
- Course instructions prefer the installed and enabled plugin in Codex and keep each skill with its own scripts and references. They respect host selection and explicit requests to test another copy. Existing instructions remain subject to review and approval, with checks for duplicate or conflicting preferences.

## 0.37.0

- La inicialización distingue el árbol numerado completo de una organización personalizada. Permite previsualizar y completar carpetas sin mover originales. La ayuda y las instrucciones del curso detallan los espacios privados.
- Nuevo diagnóstico por metadatos y traslado de conjuntos heredados a evaluaciones privadas con aprobación por pareja de rutas, comprobación de dependencias y reanudación.
- Lectura opcional de bancos GIFT con código y fórmulas HTML. El contraste de modelos antiguos admite categorías compartidas en un GIFT y conserva el orden de las opciones. La exportación de comentarios requiere evidencia independiente de los archivos distribuidos.
- Course setup supports complete numbered and custom layouts, previews missing folders and documents private areas. Legacy assessment sets can be checked and moved with individual approval. The optional HTML GIFT reader and legacy quiz checks preserve option order and require independent evidence before feedback export.

## 0.36.0

- La calibración contrasta las mejores respuestas de cada criterio con la rúbrica y reconoce todas las soluciones equivalentes. El informe privado identifica los criterios sin máximo y separa los casos pendientes o sin suficientes respuestas comparables. Los ajustes docentes se mantienen aparte.
- Calibration checks the strongest answers against the rubric and recognizes equivalent solutions. The private report distinguishes criteria without full marks from pending or insufficient evidence for comparison. Teacher adjustments remain separate.

## 0.35.0

- Revisión final de los descuentos en exámenes presenciales y defensas. Reconoce las explicaciones concisas o repartidas entre apartados y comprueba la aplicación del mismo criterio a todo el grupo.
- Final review of deductions in timed exams and defenses. Accept concise explanations supported across sections and check consistent treatment of comparable responses.

## 0.34.0

- Histogramas de notas, ayuda de rúbrica y cabecera fija con identidad y puntuación. Comentario breve para Moodle separado de los apartados en exámenes y defensas. Comprobación de informes vigentes y retirada autorizada de versiones sustituidas.
- Grade distributions, rubric hints and a sticky student and grade header. Separate short Moodle feedback for exams and written defenses. Verify current reports before retiring superseded files with permission.

- Consulta por actividad o estudiante, con una cabecera común. Cada evaluación incluye resúmenes ejecutivos, comparación de criterios y una vista de revisión que solo carga datos de una persona. Informes generales en Markdown y PDF y fichas individuales descargables sin conexión.
- Review by activity or student with shared navigation, executive summaries, criterion comparisons and an isolated student view. Generate class reports in Markdown and PDF and download individual PDFs offline.

## 0.33.0

- El portal docente reúne las correcciones del curso y permite consultar cada actividad desde su carpeta. La consulta viaja con el proyecto completo. La edición se abre desde Codex o desde Finder en macOS.
- The course portal links to each activity and supports offline review when the whole project travels together. Start editing from Codex or from Finder on macOS.

## 0.31.0

- Evaluación de actividades permite revisar evidencias complementarias entre ejercicios relacionados. Las valoraciones vinculadas a apartados modificados o ausentes quedan pendientes de revalidación, sin recalificar ni perder decisiones docentes.
- Activity grading now tracks supporting evidence across related exercises. Changed or missing transcript sections invalidate dependent decisions until review, preserving teacher adjustments without regrading.

## 0.30.0

- Evaluación de actividades revisa las interpretaciones admisibles del enunciado antes de puntuar y calibrar. El registro privado distingue alternativas válidas, requisitos incumplidos, conflictos y subsanaciones.
- Activity grading now checks reasonable interpretations before scoring and batch calibration. Private records distinguish valid alternatives, unmet requirements, conflicting rules and later corrections.

## 0.29.0

- El resumen interactivo privado permite explorar las calificaciones por ejercicio, apartado e indicador, filtrar el histograma y revisar las evidencias sin recalificar. Distingue pendientes, ajustes y validaciones docentes.
- The private grade overview lets teachers explore exercises, sections and rubric indicators, filter the histogram and inspect evidence without regrading. It distinguishes pending scores, adjustments and teacher validation.

## 0.28.0

- Evaluación de actividades permite revisar escaneos con marcas por indicador y exportar un PDF reservado por examen sin recalificar. Las notas del margen son independientes de las decisiones docentes y del LMS.
- Review annotated scans by rubric indicator and export a private PDF per exam. Margin edits leave grades, approvals and LMS feedback unchanged.

## 0.27.0

- Evaluación de actividades incorpora la calibración transversal de lotes por indicador antes de la revisión individual. El informe privado muestra respuestas, referencias justificadas, ajustes docentes y pendientes sin alterar la rúbrica.
- Activity grading now compares responses by rubric indicator before individual review. A private report separates proposals, teacher adjustments and unresolved evidence.

## 0.26.0

- La nueva skill `manuscritos-revision` digitaliza exámenes completos con enunciados, respuestas, ecuaciones editables, tablas, dibujos y referencias a las páginas originales.
- La aplicación local muestra una duda cada vez. Permite comparar el recorte con el escaneo, pedir otra interpretación al agente con pistas, editar, aplazar y reanudar. Las propuestas requieren confirmación del profesor.
- Tras el cierre explícito se puede exportar a Markdown, HTML autónomo y PDF si está disponible. Las pistas y propuestas quedan fuera del documento. La evaluación se solicita por separado.
- [Guía y ejemplo ficticio](https://github.com/cjescudero/asistente-docente/blob/v0.26.0/docs/MANUSCRITOS.md).

### English

- The new handwriting review skill digitises complete exams with questions, responses, editable equations, tables, drawings and original page references.
- The local reviewer shows one uncertainty at a time. Compare both images, request a new interpretation from the agent with hints, edit, defer and resume. Only the teacher confirms readings.
- Explicitly close the review before exporting to Markdown, standalone HTML and optional PDF. Hints and proposals stay private. Grading is a separate task.

## 0.25.0

- Al empezar en una carpeta vacía se crea el árbol numerado completo, incluidas las subcarpetas vacías. La inicialización crea automáticamente `AGENTS.md` si falta, conserva instrucciones existentes y mantiene la aprobación previa de traslados.
- La inicialización, las infografías y la ayuda distinguen el acceso a Codex con ChatGPT y con clave de API. Si falta el generador, explican las alternativas disponibles y el posible coste antes de utilizar una API independiente.
- Se actualizan las guías de instalación y uso y la ayuda visual en ambos idiomas.

### English

- Starting in an empty folder creates the complete numbered layout, including empty subfolders. Setup creates a missing `AGENTS.md` automatically, keeps existing instructions and still requires approval before moving originals.
- Setup, infographics and help distinguish ChatGPT sign-in from API key access in Codex. If image generation is unavailable, the assistant explains alternatives and potential costs before using a separate API.
- Updated installation and usage instructions and the bilingual interactive guide.

## 0.24.0

Los nuevos cuestionarios reúnen todos los modelos impresos en un único archivo ofuscado `docente/moodle.gift`. Impórtalo una sola vez en el banco de Moodle con **Obtener categoría del archivo**. Comprueba las categorías y crea una actividad por modelo sin barajar preguntas ni respuestas.

El manifiesto y la comprobación local conservan las correspondencias de cada modelo. También se pueden verificar los lotes anteriores con archivos separados.

### English

New quizzes include all printed forms in a single masked file, `instructor/moodle.gift`. Import it once into the Moodle question bank with **Get category from file** enabled. Check the categories and create one quiz per form with question and answer shuffling disabled.

The manifest and local checks preserve each form’s mappings. Previously issued quizzes with separate files can still be checked.

## 0.23.1

Los dos README, la ayuda y la guía de publicación utilizan únicamente el [DOI permanente del proyecto](https://doi.org/10.5281/zenodo.23454378) para citar Asistente docente.

### English

Both READMEs, the help skill and the publishing guide use only the [permanent project DOI](https://doi.org/10.5281/zenodo.23454378) to cite Teaching Assistant.

## 0.23.0

- La ayuda incorpora diagramas de flujo y una guía visual descargable con diez recorridos en español e inglés. Funciona sin conexión, se puede imprimir y permite copiar peticiones al chat.
- La guía explica cómo adaptar la devolución de notas y comentarios y la recogida de respuestas de cuestionarios impresos en Canvas, Brightspace, Blackboard Learn Ultra y otros LMS. El intercambio implementado sigue siendo el de Moodle.
- La nueva skill de revisión de coherencia detecta cambios al trabajar con el curso. El primer paso compara metadatos y devuelve un resumen breve. El asistente avisa de los cambios y de qué va a revisar. Si prevé una demora, lo indica antes de empezar. No hace falta programar tareas.
- El asistente identifica las fuentes, páginas del mapa, actividades, rúbricas y preguntas que conviene contrastar. Permite conservar y verificar los documentos distribuidos en cada convocatoria. La revisión respeta las calificaciones y las ediciones del profesor.
- La ayuda y la puesta en marcha distinguen tres formas de organizar los originales. Se puede elegir el idioma de las carpetas independientemente de la conversación y los materiales. Ambos README incluyen la cita de Zenodo.

### English

- Help includes flowcharts and a downloadable bilingual guide with ten workflows. It works offline, supports printing and lets you copy prompts into chat.
- The guide explains how to adapt grade and feedback workflows and masked paper quizzes for Canvas, Brightspace, Blackboard Learn Ultra and other LMSs. The built-in exchange tools still target Moodle.
- The new course consistency skill starts with a short metadata check during course use. The assistant tells you what changed and what it is checking, and warns you before work that may take a while. No scheduled tasks are needed.
- The assistant traces changes to sources, course map pages, assignments, rubrics and questions. Teachers can preserve and verify the materials issued for each sitting. The review preserves existing grades and manual edits.
- Help and setup offer three options for existing materials. Folder, conversation and material languages can be chosen independently. Both READMEs include Zenodo citation instructions.

## 0.22.0

- Al iniciar o adaptar un curso, el asistente comprueba qué herramientas están disponibles para los materiales y tareas del profesor. Distingue entre herramientas ausentes, bloqueadas y pendientes de comprobación.
- Si falta alguna, explica para qué sirve y ofrece instalarla con permiso cuando sea posible. También guía al profesor paso a paso en Windows, macOS y Linux. Las funciones opcionales pueden aplazarse.
- El diagnóstico `doctor` revisa Markdown, Excel, MathJax, Playwright, Chromium y alternativas para leer documentos y reconocer texto. La nueva opción `doctor --test-pdf` comprueba la generación de un PDF temporal con una fórmula.

### English

- Course setup checks which tools are available for the teacher’s materials and tasks. It distinguishes missing, blocked and unverified capabilities.
- The assistant explains what is needed and offers installation with permission where possible, or step-by-step guidance on Windows, macOS and Linux. Optional tools can be deferred.
- The expanded `doctor` command checks Markdown, Excel, MathJax, Playwright, Chromium and optional document and OCR tools. Run `doctor --test-pdf` to test rendering a temporary PDF with a formula.

## 0.21.0

- Al iniciar el curso, el asistente ofrece crear el mapa con todo el material docente admisible. Respeta las exclusiones y la selección anterior. La consulta comienza por `index.md` y profundiza en páginas y originales cuando hace falta.
- Las trece skills pueden proponer mejoras tras consultar el mapa. Se acumulan por defecto para revisarlas juntas. También puedes elegir revisión manual o incorporación automática de mejoras verificadas. La comprobación de cobertura se realiza durante el uso semanal o ante indicios de cambios.
- Cada actualización termina con una revisión de coherencia. El validador con `--lint` comprueba secciones, páginas aisladas y fuentes sin citas accesibles.
- El profesor realiza los pasos en Moodle con orientación del asistente. Las herramientas locales `check-moodle` y `check-moodle-feedback` ayudan a comprobar el orden de cada modelo impreso y a contrastar notas y comentarios antes y después de importar.

### English

- Course setup offers a map of all eligible teaching materials, respecting existing selections and exclusions. Start at `index.md`, follow relevant pages and consult originals when needed.
- All thirteen skills can suggest map improvements. Batch review is the default, with manual and automatic modes available. Coverage checks happen during weekly use or when changes are detected.
- Map updates include a consistency review. Use `--lint` to check internal sections, unreachable pages and missing links to source evidence.
- Teachers follow step-by-step Moodle guidance. Local tools check question order against printed forms and compare grades and feedback before and after import.

## 0.20.3

- Al iniciar o adaptar un curso con materiales existentes, el asistente pregunta si el docente prefiere conservar sus rutas o revisar una propuesta de reorganización. Cada traslado requiere aprobación de su origen y destino.
- When setting up a course with existing materials, the assistant asks whether to keep them in place or review a proposal using the plugin’s folder layout. Each move requires approval of its source and destination.

## 0.20.2

- Al iniciar un curso que ya tiene materiales, el asistente conserva las rutas existentes y usa nombres portables para las carpetas nuevas. Prepara la estructura de evaluaciones por modalidad y comprueba la configuración y el catálogo antes de cerrar.
- Course setup preserves existing material paths and uses portable names for new folders. It prepares the assessment folders by category and checks the configuration and catalogue before reporting completion.

## 0.20.1

- En Windows 11 el agente puede iniciar el proyecto con las herramientas de archivos cuando Python falta o falla al arrancar. La guía incluye el caso de `python313.dll` y cómo recuperar las utilidades que requieren Python.
- On Windows 11, the agent can set up the course using file tools when Python is missing or fails to start. The installation guide covers the `python313.dll` error and how to restore tools that require Python.

## 0.20.0

- Se separan la definición reutilizable de cada actividad, la planificación reservada del curso y las evidencias de evaluación. Se conservan las asignaciones y el orden documentado, independientemente de los códigos de tema.
- Antes de consolidar materiales, el plugin avisa de posibles datos personales, repartos y fechas. La detección es orientativa. Los documentos de Word, PDF e imágenes requieren revisión manual.
- Reusable activity briefs, private course planning and assessment evidence are kept separate. An advisory review flags possible personal data, allocations and dates before promotion. Check Word documents, PDFs and images manually.

## 0.19.0

- Estructura numerada portable en español e inglés, migración explícita y libro acumulativo por curso.
- Portable Spanish and English layouts, explicit migration and one shared gradebook per course.

## 0.18.5

- La revisión de defensas conserva los acuerdos por apartado y sincroniza enunciado, respuesta modelo, criterios y evidencias. Permite responder en el examen o en hojas aparte.
- La corrección distingue el cumplimiento de cada fase y el aprendizaje posterior. La guía incluye un caso de crédito parcial y comprobaciones para fichas en papel y digitales.

## 0.18.4

- Al preparar defensas, el asistente revisa las preguntas y tareas originales de cada práctica. Retoma resultados de la entrega para que el estudiante los explique con la teoría de clase o aplique lo aprendido a una situación nueva. La guía docente identifica qué razonamiento se puntúa y comprueba que la respuesta cabe en el tiempo previsto.
- Antes de cerrar exámenes, defensas y modelos de cuestionario, el asistente contrasta cada pregunta y subapartado con el resto de la prueba para detectar pistas sobre otras respuestas. Revisa también opciones, tablas, figuras y material de apoyo.
- Al preparar o revisar una defensa de prácticas, el asistente consulta las correcciones y el feedback autorizados. Usa las dificultades recurrentes para orientar preguntas e indicadores, sin trasladar la nota previa a la defensa.

## 0.18.3

- El libro acumulativo de Moodle y las carpetas de cada actividad se guardan en `Correcciones/`. Si el curso ya utiliza `Corrección/`, renombra esa carpeta con todo su contenido antes de exportar.
- Si el acumulado ya existe en la otra ruta, la exportación se detiene antes de crear un duplicado. Las hojas de calificación sin conexión mantienen la carpeta `correccion/` de cada lote.

## 0.18.2

- Los comentarios de evaluación comienzan con un logro comprobado y siguen el orden de los ejercicios. Cada observación explica una sola cuestión con la evidencia, la interpretación correcta y su fundamento.
- El asistente distingue errores, omisiones, contradicciones e imprecisiones de terminología o unidades. En Moodle mantiene un párrafo y numera las observaciones cuando hay varias. La revisión de redacción conserva las calificaciones.

## 0.18.1

- Al crear o actualizar el CSV acumulativo, el plugin omite la columna «Última descarga de este curso». Así se evita que Moodle rechace una fecha de exportación vacía. Se conservan las calificaciones, los comentarios y el orden de las demás columnas. La auditoría identifica la columna excluida y mantiene la huella de las cabeceras originales.

## 0.18.0

- El asistente prepara defensas escritas de prácticas con preguntas comunes y evidencias elegidas por cada estudiante. Distingue las fases de un proyecto, relaciona las observaciones con la teoría y plantea cómo comprobar una predicción en una situación nueva.
- Para ajustar el examen al tiempo disponible, estima la duración de cada bloque con respuestas de máxima puntuación. En papel deja espacio para contestar y separa el ejemplar resuelto del enunciado.
- El profesor y el asistente comparten una rúbrica y una ficha de corrección. Distinguen el dominio de la entrega de la competencia demostrada, justifican el crédito parcial y dejan pendientes los indicadores que aún requieren comprobación. Se puede corregir sin una hoja de Moodle.

## 0.17.0

- El libro de Moodle en Excel aporta solo las cabeceras. Un listado independiente identifica al alumnado. Cada actividad tiene su CSV y el curso conserva un único acumulado con las demás calificaciones.
- Al corregir de nuevo, el agente evalúa desde cero y sustituye los resultados de esa actividad después de validarlos. Una revisión de redacción conserva las notas.
- Los comentarios se leen en un párrafo. Las observaciones de distintos conceptos se numeran y cada una reúne su evidencia y su explicación. Los cuestionarios aplican este formato también en inglés.

## 0.16.1

- La inicialización propone el árbol numerado completo para nuevos cursos en español. Incluye «Alumnado» y «Salidas de campo» directamente en «02 Organización del curso» y conserva la selección expresa de fuentes para el Mapa docente.

## 0.16.0

- Nueva skill «Inglés técnico claro / Plain Technical English», inspirada directamente en ASD-STE100. Se puede pedir por separado o al crear materiales con otra skill.
- La revisión de «Español conciso» aclara la aplicación a entregables bilingües y mejora los ejemplos sobre obligaciones, hipótesis y causalidad. Ambos estilos se aplican a petición expresa.

## 0.15.1

- La inicialización usa el idioma de la petición desde el primer mensaje, también cuando el material de referencia está en otro idioma.
- Antes de mover o renombrar un original, el agente muestra el origen y el destino y espera una confirmación explícita en un turno posterior. La inicialización incorpora esta regla a las instrucciones del curso.
- En OpenCode 2.4.2, «Set up my course» inició en inglés con una lectura en inglés y con otra en español. Una prueba adicional comprobó la confirmación antes del traslado. [Registro de pruebas](docs/VERIFICACION-BILINGUE.md).

## 0.15.0

- Recorrido docente en inglés y español, con idioma de conversación y de materiales independientes. Se conserva la identidad del plugin y de las doce skills.

## 0.14.5 — 2026-11-26

- La propuesta de estructura sitúa «Alumnado» y «Salidas de campo» directamente en «02 Organización del curso». Ambas carpetas son de uso docente reservado y quedan fuera de las fuentes del Mapa docente.

## 0.14.4 — 2026-11-26

- Los cursos nuevos crean «Archivos de gestión del proyecto» al iniciarse y la ocultan automáticamente en macOS y Windows.
- Los cursos existentes conservan el nombre y la visibilidad de su carpeta de gestión. La configuración y el catálogo se guardan cuando hacen falta.

## 0.14.3 — 2026-11-26

- La guía de instalación explica cómo cargar las skills en OpenCode 1.x y 2.x desde una copia local y comprobar el primer uso con el curso de ejemplo.

## 0.14.2 — 2026-11-26

- El plugin reconoce «Archivos de gestión del proyecto», incluso oculta en Finder, y conserva la compatibilidad con «Gestión del proyecto». Si ambas existen, solicita aclarar cuál está activa.
- La documentación explica cómo trabajar con espacios docentes numerados y conservar la selección de fuentes del mapa.

## 0.14.1 — 2026-11-25

- La evaluación entrega un CSV listo para Moodle. La guía muestra cómo identificar al alumnado por correo y asignar la nota y la retroalimentación de cada actividad.

## 0.14.0 — 2026-11-25

- La evaluación revisa descuentos y máximos contra el enunciado definitivo y las evidencias de cada entrega.
- El informe docente documenta cada decisión y el comentario informativo de Moodle explica al estudiante los motivos con ejemplos de su propio trabajo.

## 0.13.0 — 2026-11-24

- Nuevo espacio opcional «Notas del curso» para las ideas y la planificación del profesor. Se puede habilitar al iniciar un curso o después, con una carpeta nueva o existente y el nombre elegido.
- Las notas quedan fuera del catálogo de materiales, del Mapa docente y de las vistas del alumnado. Incorporar una nota como referencia requiere elegir el documento, su destino y su audiencia.
- La inicialización y la ayuda explican dónde guardar los borradores y cómo proponer agrupaciones. Los cursos con tres espacios conservan su configuración.

## 0.12.0 — 2026-11-24

- Espacios asignables para fuentes, producción y entregas. La organización física del docente se conserva por defecto.
- Catálogo versionado, clasificación jerárquica, registro de operaciones y reconciliación incremental por identidad.
- Planes de organización con aprobación completa, parcial o modificada, recuperación de traslados e incorporación explícita de material de IA.
- Seguimiento de las fuentes de la wiki y sus derivados por identidad y versión. Las entregas y la gestión quedan fuera del corpus.

- La guía de primer uso cubre ChatGPT Work, Codex, Claude Cowork y Claude Code.
- Español simplificado bajo petición, como encargo independiente o combinado con otra skill.
- Criterios editoriales flexibles y actualización de las instrucciones generadas del curso y del mapa.

## 0.11.4 — 2026-10-21

- Instrucciones de curso para usar subagentes en subtareas independientes cuando el anfitrión lo permita.
- Revisión e integración centralizadas, con consolidación única de la hoja Moodle.
- Elección explícita del docente antes de usar un modelo más sencillo; autorización reutilizable por lote.
- Conservación de instrucciones previas y ejemplos actualizados.

## 0.11.3 — 2026-10-21

- Presentación para profesorado en `.zenodo.json`, con recorridos, alcance y enlaces.
- Metadatos incluidos en el paquete fuente; DOI y versión gestionados por la integración GitHub–Zenodo.
- Incluye la guía visual de los procesos docentes.

## 0.11.2 — 2026-10-21

- Categorías Moodle por cuestionario y nombre visible Modelo 01, Modelo 02…
- Categoría y nombre registrados en el manifiesto y explicados en el LEEME.
- Pesos, tolerancias e identificadores técnicos conservados.

## 0.11.1 — 2026-10-21

- Al terminar una actividad, ofrecer preparar su carpeta de recepción con el
  mismo identificador, separando trabajos recibidos, hoja Moodle y corrección.
- LEEME reutilizable con enlaces a los criterios, entradas necesarias y petición
  de evaluación; reutilización de lotes existentes sin sobrescrituras.
- Aclarar el uso de CSV frente a Excel y el encargo conjunto de corrección,
  calificaciones y feedback. El profesor no tiene que preparar JSON.
- Ejemplo completo de recepción y revisión de referencias antiguas en las
  instrucciones de actividades y calificaciones.

### Presentación y puntuaciones de cuestionarios

- Cabecera compacta, identificación en dos columnas y opciones con círculos o cuadrados.
- Criterios predeterminados compartidos por bancos y modelos; pesos negativos GIFT conservados.
- Comprobaciones técnicas de Moodle reservadas al docente.

## 0.11.0 — 2026-10-21

- Nuevos cursos `curso-v3`: materiales nuevos en `materiales_generados/` y
  configuración e inventario en `_datos_internos_proyecto/`.
- Cada material usa `_datos_internos/` para sus registros. Los cuestionarios
  reúnen allí selección, manifiesto, cobertura y bancos congelados, con enlaces
  a modelos, solucionarios y GIFT en su `LEEME.md`.
- Catálogos y registros del mapa en carpetas técnicas de su ámbito. El formato
  de proyecto admitido es `curso-v3`; una configuración en otra ubicación o de
  otra versión produce un diagnóstico en lugar de leerse como curso vigente.
- Reorganización guiada y previsualizada de materiales aportados, sin traslados
  automáticos ni regeneración de cuestionarios utilizados. Se conserva la ayuda inline
  preparada en 0.10.1.
- Nombres de archivos y ejemplos del flujo actual normalizados a
  «cuestionario». La CLI usa `build-cuestionarios`. El módulo Python pasa a
  `docencia.cuestionarios`.

## 0.10.1 — preparación local

- Ayuda inline mediante `proyecto-docente-ayuda` ante dudas de uso, archivos, resultados, posibilidades y siguientes pasos, también durante otras skills y al orientar al cierre.
- Recuperar el contexto disponible de la conversación y comprobar el estado pertinente del curso; evitar preguntas repetidas, menús innecesarios y cierres recursivos.
- Preferencia de invocación implícita explícita e instrucciones de curso generadas para estructuras existentes y nuevas, conservando el procedimiento de conflictos.

## 0.10.0 — 2026-10-21

- Entrega de bancos como archivos GIFT y metadatos individuales; ZIP opcional.
  Identificadores nuevos por principal y variante: `01-A`, `01-B`, `02-A`…
  Los IDs y snapshots anteriores se conservan.

- Tres skills agrupadas bajo Cuestionarios y carpetas `cuestionarios/` para cursos nuevos; rutas anteriores y registros `examen` conservados.
- Cuatro modelos por defecto, propuesta razonada de cantidad y duración y bancos con preguntas principales y variantes identificadas.
- Selección sin dos variantes de una misma principal por modelo y preferencia por familias distintas entre modelos.
- Wiki explicativa con conceptos, relaciones, condiciones, ejemplos y límites trazables; índice como navegación, originales para profundizar y verificar.
- Leyenda de destinatarios del grafo y distintivo para materiales pendientes de clasificar.

## 0.9.0 — 2026-10-21

- Doce skills con identificadores y nombres visibles agrupados por categoría,
  descripciones de interfaz y equivalencias documentadas, sin alias duplicados.
- Creación y visualización del mapa unificadas: crear o actualizar, regenerar
  solo vistas, o mostrar las existentes; consulta separada de solo lectura.
- Inicialización y adaptación con inventario previo, clasificación contrastada,
  propuesta concreta de movimientos y aprobación completa o parcial; conservar
  la organización si se rechaza, sin ampliar el corpus automáticamente.

- Nuevos cursos con estructura `curso-v2`: originales en `fuentes/`, trabajos
  nuevos por tipo en `creados/`, mapa independiente y resultados privados con
  archivos recibidos y correcciones separados.
- Estados visibles y registro `material-docente.json`, sin mover materiales al
  revisarlos o reutilizarlos. La wiki exige selección explícita y estado
  revisado o listo para incorporar documentos creados.
- Cierre contextual de las doce skills: inicio → mapa; actividad → corrección;
  banco → modelos impresos → feedback. Comprobar indicios antes de proponer
  repetir resultados y explicar las entradas pendientes, sin ejecutar otro flujo.
- Español claro por defecto y apoyos de apuntes y diapositivas visuales
  individuales, respetando las preferencias del profesor.
- Catálogos con rutas relativas al curso para combinar bancos originales y
  nuevos sin copias; exámenes con separación de alumnado y docente mediante
  `--layout curso-v2`, conservando la salida anterior.
- Compatibilidad con `curso-v1`, propuesta de migración sin movimientos
  automáticos, ejemplos actualizados y paquetes desde una fuente común.

## 0.8.0 — 2026-10-20

- Salida UTF-8 explícita de la CLI y del ejemplo reproducible, también en
  terminales de Windows con codificación heredada; lecturas de pruebas portables.

- Nueva skill `orientar-docente`: trece skills, ayuda contextual y ejemplos de
  peticiones sin ejecutar otros procesos. La inicialización recomienda el mapa
  y ofrece orientación, conservando el encargo explícito para crearlo.
- Carpeta de entregas por actividad y convocatoria, fuera de la wiki;
  actualización aditiva con conservación de instrucciones y consulta de conflictos.
- Diseño dialogado de actividades para cualquier disciplina y alumnado con
  acceso a IA; enunciado, plantillas, rúbrica docente y registro de versión.
- Bancos vinculados a uno o varios materiales, catálogo validado y composición
  reproducible de modelos con cuotas, procedencia y cobertura verificables.
- Exportación de evaluaciones estructuradas a hoja de tarea o libro de
  calificaciones Moodle, con cálculos comprobados, auditoría y bloqueos de ambigüedad.
- Feedback con hasta tres prioridades, umbral y evidencia configurables, y
  cruce opcional con el libro de calificaciones sin modificar sus notas.
- Ejemplos sintéticos, compatibilidad con bancos y manifiestos anteriores y
  paquetes comunes. Las importaciones reales y la publicación son pasos separados.

## 0.7.0 — código en main

- Inicio rápido con incorporación de marketplaces GitHub e instalación posterior;
  guías separadas para profesores, administradores y usuarios avanzados.
  Sin distribución en los directorios públicos de ChatGPT o Claude.
- Puesta en marcha guiada con estructura de curso, configuración de fuentes,
  LEEME e instrucciones locales respetadas; no crea ni propone la wiki.
- Selección explícita de carpetas y exclusiones, diagnóstico de entradas y
  previsualización de la preparación y de las migraciones.
- Corpus separado de resultados, borradores y mapa; revisión de dependencias
  al retirar fuentes y comprobación previa a generar derivados.
- Nombres de las doce skills sin prefijo y tabla de equivalencias para actualizar
  proyectos anteriores sin duplicar skills.
- Materiales en una sola ubicación y guía para profesores en tres pasos;
  documentación de compatibilidad, capacidades y migración.
- Fuente y marketplaces 0.7.0 en la rama `main`. Se conserva la release 0.6.0;
  la actualización del código no crea una nueva release ni acredita instalaciones
  reales en los anfitriones.

## 0.6.0

- Preparación para GitHub bajo MIT, con repositorio y avisos de terceros.
- Catálogos de instalación y adaptadores Claude/Codex generados desde una fuente.
- Instalador Python común a macOS, Linux y Windows, con PDF y desarrollo opcionales.
- Fuente distribuible sin entornos, cachés ni datos operativos; comprobación pública.
- Apuntes en el idioma del encargo, identificadores de evaluación configurables
  y ficha vacía sin disciplina, nivel ni escala heredados.
- Guías públicas de instalación, contribución y publicación y CI multiplataforma.
- Código QR del repositorio en el README y PNG reutilizable en presentaciones.
- Conservación de saltos de línea e integridad de dependencias al clonar en Windows.

## 0.5.2

- La inicialización respeta contenido y organización del AGENTS.md existente,
  modifica solo lo indicado y pregunta ante cualquier conflicto.
- Registra español claro como preferencia del proyecto y aclara ubicación y
  tipos de materiales solo cuando faltan. No inicia la creación del mapa.
- La skill de redacción admite la selección predeterminada explícita del proyecto.

## 0.5.1

- Iniciar el proyecto prepara únicamente sus instrucciones generales; no ofrece
  ni invoca la creación del Mapa docente ni pregunta por sus carpetas.
- Crear o actualizar el mapa integra en el `AGENTS.md` del proyecto la consulta
  del índice como punto de partida, con recorrido de los enlaces pertinentes y
  acceso a los originales cuando haga falta, sin leer todo el corpus.
- La plantilla de consulta pertenece a la skill de crear el mapa. Conserva y
  actualiza el bloque existente, incluido el creado con 0.5.0, sin duplicarlo ni
  reemplazar las reglas del profesor. No exige inicializar antes el proyecto.

## 0.5.0

- Nueva `iniciar-proyecto-docente`, con plantilla para crear o completar
  el `AGENTS.md` del proyecto docente conservando sus instrucciones existentes.
  El plugin reúne doce skills.
- Las tareas docentes parten del índice de la wiki, recorren los enlaces
  pertinentes de forma recursiva y consultan los originales cuando necesitan
  verificar la evidencia. La consulta evita ciclos y respeta vigencia y acceso.
- Tras preparar las instrucciones, se propone crear el mapa y se solicitan las
  carpetas de origen que falten. Se reutilizan decisiones y mapas existentes;
  aplazar la wiki deja un estado pendiente explícito.
- El `AGENTS.md` del plugin recoge la comprobación en navegador del lector y del
  grafo, con revisión de navegación, Reorganizar, filtros y selección.

## 0.4.0

- «Reorganizar» distribuye los nodos y relaciones visibles, conserva filtros y
  selección y tiene en cuenta etiquetas y proporción de la pantalla. «Ajustar»
  conserva las posiciones y solo cambia el encuadre.
- Lector `index.html` autónomo desde el índice y las páginas Markdown registradas,
  con navegación, búsqueda, anclas, historial del navegador y acceso al original.
  El contenido reservado se distingue y el lector completo es de uso docente.
- El panel del grafo ofrece los documentos de la wiki asociados al nodo, tanto
  renderizados como en Markdown. El lector enlaza de vuelta al grafo.
- La creación del mapa genera ambos derivados. Nuevo `build_wiki.py` y opción
  `--wiki-output` de `build_graph.py`; se conserva la generación de grafos aislados.
- La exportación estudiantil sigue sin enlaces a archivos ni lector docente.

## 0.3.0

- Mapa docente como nombre propio: crear, consultar y visualizar; once skills en total.
- Markdown estándar y enlaces relativos, sin frontmatter obligatorio ni dependencia
  de Notion u Obsidian.
- Registro de fuentes versión 2 con varias carpetas elegidas explícitamente,
  `source_roots` y `pages`; originales intactos y tipos separados de accesos.
- Organización de conceptos, presentaciones, apuntes, prácticas y talleres, con
  evaluaciones, soluciones y criterios reservados separados.
- Grafo HTML autónomo con arrastre, zoom, búsqueda, filtros y panel; se actualiza
  al mantener el mapa cuando hay Python y se puede regenerar por separado.
- Vista docente con enlaces a archivos y evaluaciones ocultas inicialmente como
  filtro; vista estudiantil sin datos no autorizados ni dependencias transitivas,
  y sin enlaces salientes a archivos.
- Compatibilidad de validación con registros de versión 1; migración solicitada
  en una copia del mapa, sin modificar los originales.
- Ejemplo de siete fuentes en dos raíces y grafos para ambas audiencias;
  paquetes Agent Plugins y Claude actualizados desde una fuente común.

## 0.2.0

- Dos skills nuevas: organizar y consultar la biblioteca docente; diez en total.
- Índice del material del profesor con fichas de fuentes y mapas temáticos,
  distinguiendo vigencia, acceso y alcance real de lectura.
- Plantillas portables, ejemplo sintético y consulta resuelta con fuentes precisas.
- Validador de inventario, enlaces y huellas; lectura sin cambios en las fuentes.
- Adaptación conceptual de WikiForge, Wiki Query y LLM Wiki con procedencia.
- Los dos paquetes incluyen las nuevas capacidades desde la misma fuente.

## 0.1.0

- Ocho skills genéricas y ficha docente reutilizable.
- Parser GIFT estricto y modelos reproducibles desde una fuente ordenada común.
- PDF/HTML del estudiante y solucionario separados, GIFT ofuscado y snapshot.
- Feedback conceptual configurable, CSV conservador e informe de incidencias.
- MathJax local y comprobación explícita de capacidades PDF.
- Paquetes Agent Plugins y Claude generados desde los mismos contenidos.
- Ejemplos sintéticos de humanidades y ciencias y pruebas de regresión.

Las instalaciones en ChatGPT Work y Claude Cowork y las importaciones en Moodle
se verifican por separado; véase [validación](docs/VALIDACION.md).
