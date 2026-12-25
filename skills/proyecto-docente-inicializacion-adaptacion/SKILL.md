---
name: proyecto-docente-inicializacion-adaptacion
description: "Use for course setup, tool checks, installation guidance and adaptation, including requests to reorganise the course or to move or rename an original course file or folder. Reply in the user's language from the first message. Show exact paths and wait for approval before moving originals. “Set up my course” starts in English. Offer to organise, move intact or keep existing materials in place. Usar para iniciar o adaptar un curso, comprobar herramientas y ayudar a instalar las necesarias, asignar carpetas, habilitar notas y cuando se pida reorganizar, mover o renombrar originales del curso. Responder en el idioma de la petición desde el primer mensaje y esperar confirmación explícita de las rutas de cada traslado."
---

# Proyecto docente: inicialización y adaptación

## Al crear el curso / New course

«Inicia mi proyecto docente» autoriza crear la estructura y el archivo de instrucciones en la raíz elegida. En una carpeta vacía crea **ahora** todo el árbol numerado del idioma elegido, incluidas las subcarpetas vacías y gestión, salvo que el profesor indique otra organización. No esperes a la primera actividad ni a una instalación opcional. Si solo pide una explicación o previsualización, no escribas.

En todo proyecto nuevo, también al partir de materiales existentes y sin Python, **crea automáticamente `AGENTS.md` si falta**. No pidas una confirmación aparte ni exijas conocimientos técnicos. Explica al cierre que guarda las reglas para próximas sesiones. Si existe, conserva su contenido y consulta los conflictos. Si no puedes escribirlo, indica qué falta y cómo dar acceso. No declares completado el inicio.

“Set up my course” includes creating the full numbered tree in an empty folder and writing a missing root `AGENTS.md` without a separate prompt. Respect existing instructions, custom layouts and preview-only requests. Moving originals still requires explicit approval.

## First response and original files

Choose the conversation language from the teacher's request before sending any visible text. Follow an explicit language preference from the teacher if one applies. “Set up my course” means English from the first progress update through questions, proposals and the final response, even when the course files, filenames or skill instructions are in Spanish. Carry the chosen language into related skills. Apply the [language settings](../../docs/LANGUAGES.md) separately to generated materials.

Before moving or renaming any original, display the exact source and destination for each proposed move, ask for explicit approval and end the turn. Do this even when the initial request supplies both paths. Apply only the moves covered by the teacher's subsequent reply. If the teacher changes a destination, show the revised move and wait for approval of that move.

Elige el idioma a partir de la petición antes de enviar el primer mensaje visible. Úsalo también en los avisos de progreso, las preguntas y el cierre. El idioma de las fuentes y de los nombres de carpeta puede ser distinto. «Inicia mi proyecto docente» empieza en español. Para mover o renombrar cualquier original, muestra los orígenes y destinos exactos, pregunta si los aprueba y termina el turno. Ejecuta solo los traslados que cubra la respuesta posterior.

Inspect the course folder using file tools. Use the [portable layout](../../docs/PORTABLE.md) for newly created paths, including when adapting a folder that already contains course materials. Keep existing paths unless the teacher later approves specific moves. Follow the [setup and verification procedure](../../docs/PORTABLE.md#adaptar-una-carpeta-con-materiales) for a mixed layout, using a verified Python interpreter or the file-based fallback. Pass a requested persistent material preference via `--output-language en|es` when using `init-project`. Use the [English course profile](../../templates/en/course-profile.md) when appropriate.

On Windows, an executable on PATH or in a copied virtual environment is not proof that Python works. If no working interpreter has been verified, start with file tools instead of invoking `python.exe` to check availability. If Windows reports a missing Python DLL or an interpreter cannot start, stop using that executable. Keep setup going with file tools and explain which later operations need a working local runtime. Offer to install missing tools where possible, or guide the teacher through setup for their OS. Wait for consent before installing.

Guiar al profesor ante «Inicia mi proyecto docente» o «Adapta mi curso existente»
hasta un proyecto preparado para trabajar. No exigir comandos ni una ficha completa. Esta skill prepara la
estructura y las instrucciones; no inicia otro flujo docente.

Si el docente pide expresamente [español conciso](../espanol-conciso-redaccion/SKILL.md) o [inglés técnico claro](../ingles-tecnico-claro-redaccion/SKILL.md), invocar la skill elegida y aplicarla al texto indicado dentro de este encargo. Una preferencia expresa para el curso rige en el idioma correspondiente.

Ante dudas sobre el uso, flujo, archivos o resultados del plugin, o preguntas
sobre siguientes pasos y posibilidades, invocar
[Proyecto docente: ayuda](../proyecto-docente-ayuda/SKILL.md) antes de responder.
Transferirle el objetivo, las decisiones conocidas y los resultados de esta tarea;
tras resolver la duda, retomar el encargo ya autorizado.

## Comprobar las herramientas al empezar

Antes de crear o modificar el curso, revisar las instrucciones y aplicar el [diagnóstico de herramientas](../../docs/INSTALACION.md#comprobación-de-herramientas-al-iniciar). Hacerlo en cada inicio, incluso sin Python. Reutilizar resultados válidos de la misma sesión.

1. Distinguir el equipo del profesor del entorno donde trabaja el agente. Comprobar acceso al curso, lectura de instrucciones, posibilidad de escribir, ejecutar comandos, descargar e instalar. Revisar los formatos presentes y las herramientas nativas del anfitrión sin abrir entregas ni ejecutar archivos del curso.
2. Con Python 3.10+ verificado, ejecutar `scripts/docencia.py doctor` desde la instalación de confianza. Revisar Markdown, Excel, MathJax, Playwright, Chromium y las alternativas para documentos, diapositivas, PDF y OCR. Si procede exportar PDF, usar `doctor --test-pdf`. Sin intérprete o terminal, comprobar lo posible con las herramientas del anfitrión. Distinguir ausente, detectado, comprobado, bloqueado y desconocido.
3. Explicar en el idioma de la petición qué funciona, qué falta instalar y para qué tarea, y qué es opcional. Si hay carencias, ofrecer instalar las herramientas necesarias cuando sea posible. Indicar componentes, destino, descargas y permisos. Esperar aprobación específica antes de instalar. Si no es posible o lo prefiere el profesor, guiarle paso a paso según su sistema operativo. Si aplaza, conservar los avances posibles sin insistir.
4. Tras la instalación, repetir las pruebas en el entorno que usará el curso. Dar el resultado y retomar la preparación. El permiso para instalar no autoriza mover originales ni crear el mapa. No bloquear la estructura por complementos ausentes.

**Ilustraciones opcionales.** Al iniciar, comprueba si la sesión ofrece generación de imágenes. Informa brevemente de su disponibilidad, sin generar una prueba, consumir créditos ni retrasar la creación del curso. En Codex distingue, si consta, la **cuenta de ChatGPT** (depende del plan, modelo y configuración) de la **clave de API** (puede faltar el generador integrado). No deduzcas el acceso de una variable de entorno ni inspecciones credenciales. Si se desconoce, indica «sin comprobar» y aplaza las preguntas hasta que se necesite ilustrar. Si falta, explica que se puede usar una cuenta compatible autorizada, una API independiente con permiso y posible coste, o un prompt reutilizable. Sigue el [diagnóstico de imágenes](../../docs/INSTALACION.md#si-no-se-puede-generar-una-imagen). No exijas instalar ImageGen.

## Reconocer el curso y acordar los espacios

[Definición, planificación y evaluación / Activity lifecycle](../../docs/ACTIVIDADES.md#definición-planificación-y-evaluación). Identifica las tres ubicaciones por actividad. Antes de consolidar, revisa `course_review` y separa los datos de la edición sin mover originales automáticamente.

Identify all three locations per activity. Review `course_review` before promotion and isolate course-specific records without automatically moving originals.

1. Leer las instrucciones, comprobar si el curso ya está configurado e inspeccionar la raíz, incluidas las carpetas y los archivos sueltos. Aplicar la [elección inicial](#elegir-el-destino-de-los-originales) antes de escribir. Distinguir una carpeta sin materiales de otra inaccesible o con contenido por aclarar.
2. Aplicar el [contrato de organización](../../docs/PROYECTO-DOCENTE.md). Distinguir las rutas existentes que se reutilizan de las nuevas que se proponen. Para las nuevas usar minúsculas ASCII y guiones, también al adaptar un curso con materiales. En español, usar `03-material-generado-ia/`, `04-evaluaciones/` y `gestion-del-proyecto/` para los espacios que falten. Dentro de evaluaciones, proponer la ruta por modalidad y actividad según [ASSESSMENTS.md](../../docs/ASSESSMENTS.md). Si se necesita una carpeta descriptiva para documentación nueva, `proyecto-docente/` sigue la misma convención. Conservar la configuración, las instrucciones del docente y el nombre y visibilidad de la gestión ya existente. Presentar la previsualización y consultar conflictos.
3. Acordar las raíces y exclusiones que podrán alimentar la wiki. Admitir la selección aplazada. En todos los recorridos, incluso por enlaces, mantener fuera las notas de trabajo del profesor, entregas, correcciones, datos personales, gestión y salidas pendientes de consolidación. Una tarea puntual puede utilizar un material generado como entrada expresa sin incorporarlo a la wiki.
4. Una vez comprobadas las asignaciones, invocar la [revisión de coherencia](../proyecto-docente-revision-coherencia/SKILL.md). Empezar por `coherence-check RUTA` sin opciones. Avisar de los cambios y de qué se va a procesar. Si se prevé espera, advertirlo antes de empezar. Con materiales y autorización de escritura, conciliar el inventario privado con `--sync`. Acotar mediante `--scope` cuando proceda. No enviar el listado completo al modelo ni resumir todas las fuentes al iniciar. Analizar agrupaciones antes que archivos sueltos. Reservar las confirmaciones de clasificación al docente. Inventariar y seleccionar para el mapa no acreditan lectura.

Incluir en el AGENTS.md del curso, también al prepararlo sin Python, la revisión de metadatos al primer uso de cada sesión, la comprobación acotada antes de reutilizar fuentes y el registro de resultados. Indicar los avisos de cambios, procesamiento y posibles demoras. Respetar consultas de solo lectura, protección de convocatorias y permisos de actualización. En un curso existente con instrucciones previas, proponer únicamente el ajuste del bloque gestionado y consultar los conflictos. No exigir modificarlo para aplicar la revisión desde las skills.

## Elegir el destino de los originales

Explicar al empezar que se puede usar una carpeta existente y elegir por separado el idioma de conversación, el de los materiales y el de las carpetas nuevas (español o inglés). Proponer los idiomas de la petición salvo preferencias conocidas. Mostrar los nombres reales de las carpetas en el idioma de estructura elegido. Conservar las rutas configuradas al cambiar de idioma.

**Con materiales y sin decisión previa**, formular una sola pregunta en el idioma del docente. Presentar estas tres opciones por orden de recomendación y esperar la respuesta antes de aplicar la estructura. Por ejemplo, «¿Cómo quieres guardar tus materiales actuales?».

1. **Organizarlos dentro de Material docente (recomendado).** Clasificar según el contenido y proponer destinos bajo `01-material-docente/` o `01-teaching-materials/` para separar los originales de lo generado por IA. Conservar juntas las unidades relacionadas. Verificar los indicios de los nombres y consultar dudas que afecten al destino.
2. **Moverlos juntos sin reorganizar.** Trasladar a Material docente las carpetas completas y los archivos docentes sueltos de la raíz. Conservar nombres y árbol interno. No intercalar categorías, dividir, fusionar ni crear una segunda carpeta de Material docente dentro de la primera.
3. **Dejarlos donde están.** Reutilizar las rutas, conservar también los archivos sueltos y añadir solo los espacios acordados que falten. Advertir que ver originales y carpetas nuevas en la misma raíz puede causar confusión, aunque los contenidos generados por IA tengan su propio espacio.

Si ya eligió o el curso está configurado, respetar lo acordado sin repetir la pregunta. «Conserva la estructura» puede significar 2 o 3. Si no está claro, preguntar si quiere mover el conjunto o conservar también su ubicación. No deducir una autorización del orden recomendado.

**Sin materiales**, omitir la elección de traslados. Crear el árbol numerado completo y explicar desde el inicio que puede aportar contenidos más adelante en el chat, uno a uno, en un ZIP, mediante rutas accesibles o directamente en la carpeta. Adaptarse a los adjuntos que admita el anfitrión. Antes de incorporar un ZIP, revisar su contenido, conservar la jerarquía acordada y evitar rutas externas y sobrescrituras. Aplazar el mapa hasta contar con fuentes.

## Preparar y comprobar la estructura elegida

- Mostrar el árbol acordado a partir del [esquema español](../../docs/PROYECTO-DOCENTE.md#propuesta-de-estructura-numerada-en-español) o del [inglés](../../docs/PROYECTO-DOCENTE.md#portable-english-layout). En propuestas completas mantener alumnado y salidas de campo directamente bajo organización del curso. Adaptar la vista a la opción elegida.
- En las opciones 1 y 2, identificar qué se conserva y presentar los pares origen–destino, dependencias, enlaces y colisiones. Excluir instrucciones, gestión, datos privados, entregas y productos de IA. Detenerse ante carpetas mixtas dudosas. **La elección solo autoriza preparar el plan.** Esperar aprobación posterior de las rutas exactas. Admitir una parte y volver a consultar los destinos modificados.
- Seguir el [procedimiento para originales sin asignar](../../docs/PORTABLE.md#adaptar-una-carpeta-con-materiales). En cursos configurados usar los procedimientos de organización o migración de abajo. Verificar integridad y enlaces. No ampliar la selección del mapa por un traslado.
- Para una carpeta vacía ejecutar `python scripts/docencia.py init-project RUTA --language es`. La opción `--dry-run` solo previsualiza. Con materiales y sin configuración, usar `init-project --portable --spaces` con las asignaciones acordadas. En ambas utilidades adaptar `--language` a la conversación, `--layout-language` al árbol nuevo y `--output-language` a la preferencia persistente de materiales si se indicó. Sin Python operativo seguir la [preparación mediante archivos](../../docs/PORTABLE.md#iniciar-con-herramientas-de-archivos).

### Estructura, reparación y pendientes / Layout, repair and remaining materials

- Con materiales existentes ofrecer también el [árbol completo o la adaptación personalizada](../../docs/PORTABLE.md#elegir-y-comprobar-la-estructura). “Would you like the full numbered layout or just your chosen folders?” Separar esta decisión de los traslados. Usar `--layout numbered` con las raíces estándar 01, 03 y 04 o `--layout custom` para limitarse a las asignadas, incluso si coinciden. Al preparar por archivos, registrar `layout` y explicar en las instrucciones la modalidad, las rutas privadas y sus exclusiones.
- En cursos configurados consultar `check-project`. Si aparecen `optional_directories`, confirmar la modalidad. Para `missing_directories`, ofrecer completar lo acordado. Previsualizar con `init-project RUTA --layout numbered --dry-run` o su equivalente personalizado. Tras aceptación retirar solo `--dry-run`. Conservar plan docente, selección de fuentes, instrucciones manuales y permisos. Presentar cualquier propuesta de cambio de instrucciones por separado.
- Explicar que 02 guarda horarios, calendario y semanas lectivas. Reservar `alumnado/` o `student-records/` para el listado oficial, asuntos particulares e informes de apoyo a la diversidad. Mantener toda la organización académica, las evaluaciones y los informes privados fuera del catálogo docente, mapa y vistas del alumnado, también por enlaces.
- Revisar la raíz antes y después de adaptar. Ejecutar `python scripts/private_sets.py RUTA` o resumir solo metadatos por grupos sin identificadores. No abrir expedientes. Proponer destinos por función para bancos, modelos, resultados, históricos e informes sueltos. Mantener visibles los pendientes aunque estén excluidos del mapa. Preguntar por los casos dudosos.
- Para conjuntos heredados sin asignar ni catalogar destinados a evaluaciones, seguir el [traslado privado](../../docs/PORTABLE.md#una-autorización-por-par). Mostrar al docente en privado cada par exacto con dependencias y enlaces. Conservar juntos bancos, manifiestos, GIFT y PDF de todos los idiomas. Consultar bases ambiguas. Bloquear roturas nuevas. Comprobar equivalencias de skills antes de sugerirlas. No editar instrucciones sin permiso. Ejecutar con la huella solo tras aprobación posterior del par. Si se separa una parte, comprobar de nuevo el contenido restante, previsualizar y solicitar otra aprobación para el contenedor. Comprobar el diario y la integridad tras cada traslado. Sin Python operativo aplazar los movimientos.

### Acceso a las correcciones / Grade review

Al crear el árbol numerado en una carpeta vacía, comprueba los [accesos a las correcciones](../../docs/PORTAL.md) en la raíz de evaluaciones. Explica cuál abre la consulta y cuál permite editar. Comprueba la navegación por actividad y estudiante, la cabecera común y la separación de informes y datos técnicos. Usa una actividad ficticia fuera del proyecto para probar ambas vistas si aún no hay correcciones. Para incorporar el portal a un curso existente con estructura compatible, ejecuta `python scripts/portal.py preparar RUTA --lang es` al solicitarlo el docente. Respeta las rutas acordadas. En una previsualización, deja todo sin cambios. Si falta Python, conserva el árbol creado mediante archivos e indica que la preparación del portal sigue pendiente.

Check shared navigation and separate activity and student views with synthetic data outside the course. For a new numbered course, check the review links in the assessments folder. Use `--lang en` for the English interface. Keep folder names independent of the interface language. Respect previews, private records and custom layouts.

## Añadir un cuaderno docente a petición

Para ideas de clase, propuestas de examen o planificación personal, explicar la opción «Notas del curso». Usa `05-anotaciones/` o `05-course-notes/` si ya está incluida en el árbol. Si no existe un espacio de notas en un curso personalizado, añadirlo solo a petición. Reutilizar el nombre y la carpeta que indique o usar `Notas del curso/` si prefiere una carpeta nueva con el nombre recomendado. En un curso configurado conservar los tres espacios existentes y la selección de fuentes. Aplicar las opciones del [contrato del curso](../../docs/PROYECTO-DOCENTE.md#guardar-ideas-y-borradores-del-profesor).

Mantener las notas accesibles para la edición del profesor y fuera del catálogo ordinario, el mapa y las vistas del alumnado. Para organizar ideas, proponer una agrupación por temas o por finalidad y conservar los archivos en su ubicación hasta recibir una petición concreta. El nombre de la carpeta expresa su uso editorial. Los permisos efectivos dependen del almacenamiento.

Si se pide consolidar una nota, identificar el documento elegido, revisar su contenido para el destino y la audiencia acordados, y comprobar colisiones antes de incorporarlo al espacio de referencia. Registrar la incorporación como material del profesor y comprobar la selección para la wiki. La promoción por identificador del catálogo corresponde a las producciones de IA ya inventariadas.

## Organizar, reclasificar y consolidar

Para ordenar materiales dentro de los espacios asignados, reconciliar el catálogo y preparar un plan por identidad con `organize-plan`. Tras aprobar los pares concretos, ejecutar la selección correspondiente con `organize-apply`. Para cambiar las propias raíces o sus asignaciones, aplicar el [procedimiento de migración](../../docs/PORTABLE.md#migración-de-un-curso-v4). Si el docente solo quiere crear carpetas de categorías vacías, acordar sus nombres y conservar los materiales donde están. Si faltan las utilidades, dejar el traslado pendiente. Comprobar el informe y los enlaces. Reanudar una operación interrumpida con su mismo plan y el alcance ya aprobado.

Solo promover material generado por decisión expresa del docente. Mantener el origen IA y el identificador. Comprobar la selección y actualizar los derivados que correspondan. Si ya existe una wiki, revisar los cambios pendientes según la [skill del mapa](../mapa-docente-creacion-visualizacion/SKILL.md). Ante un nuevo original preservar su árbol, identificarlo en el catálogo y revisar únicamente las síntesis que lo requieran.

## Cierre y anfitriones

Si se solicita la adopción de un curso anterior, explicar las correspondencias y preservar los originales, instrucciones y cuestionarios congelados. Tras aceptar la propuesta usar `--adopt-v3` y reconciliar el catálogo. Repetir la inicialización sin esa decisión conserva el curso.

Comprueba siempre que `AGENTS.md` sea legible y contenga las reglas del curso. Contrasta todas las rutas acordadas con la modalidad elegida, también cuando había materiales previos. Antes de declarar el curso preparado, comprueba el código de salida, el JSON y los cambios reales. Una salida vacía, un fallo o una propuesta pendiente requieren comprobar lo que se escribió antes de reintentar o continuar mediante archivos. Ejecuta `check-project` después de aplicar y revisa sus avisos. Si trabajaste sin Python, vuelve a leer `AGENTS.md` y la configuración, comprueba las rutas acordadas y aclara que la validación de la CLI y el catálogo siguen pendientes si no se ejecutaron. Comprueba también que el anfitrión pueda leer las instrucciones del curso.

Indicar las carpetas asignadas, las funciones verificadas, las instalaciones realizadas y las decisiones o limitaciones pendientes. Invocar la ayuda inline para orientar el cierre. Si aún no hay materiales, recordar cómo aportarlos y aplazar el mapa. Si hay fuentes, falta el mapa y el docente aún no ha decidido, preguntar «¿Quieres que cree un mapa docente para localizar y reutilizar los materiales en las próximas tareas? Incluiré todo el material docente admisible de las carpetas acordadas. Puedes indicar qué excluir. Las exclusiones reducen la cobertura del índice y pueden hacer más lenta la búsqueda». En inglés, “Would you like me to create a course map to find and reuse materials in future tasks? I’ll include all eligible teaching materials in the agreed folders. You can specify exclusions, which may make searches slower or less complete.”

Al ofrecer el mapa, explicar la [mejora continua](../../docs/MAPA-DOCENTE.md#mejora-continua). «Por defecto guardaré propuestas para revisarlas juntas. ¿Prefieres que consulte cada mejora o que incorpore automáticamente las que se puedan verificar sin dudas?» / “By default I’ll collect suggestions for batch review. Would you prefer to approve each change or automatically incorporate verified, unambiguous improvements?” No exigir otra respuesta para usar la modalidad acumulativa. Respetar la elección previa. Guardar la elección con `init-project --wiki-mode cumulative|manual|automatic` sobre el curso o el campo `wiki_mode` al preparar archivos. Nunca deducir autorización automática de un sí a crear el mapa.

Mostrar las rutas reales y respetar cualquier selección previa. Esperar la respuesta. Si acepta, guardar el alcance acordado y pasar a [crear el mapa](../mapa-docente-creacion-visualizacion/SKILL.md). Si faltan materiales, explicar qué falta y aplazar la creación. Si declina o lo deja para después, cerrar sin crear el mapa ni insistir. Si ya existe, comprobar su cobertura según las instrucciones del proyecto.

En cursos con carpetas numeradas, consultar los espacios y la selección del JSON. Localizar la carpeta de gestión existente como `gestion-del-proyecto/`, `project-management/`, `Archivos de gestión del proyecto/` o `Gestión del proyecto/`, también cuando esté oculta en Finder.

En cursos portables aplica la [convención de nombres](../../docs/PORTABLE.md) a las nuevas rutas descriptivas y consulta los espacios configurados. Conserva los originales y los nombres técnicos obligatorios. Para calificaciones sigue la [organización por modalidad](../../docs/ASSESSMENTS.md).
In portable courses use [portable names](../../docs/PORTABLE.md) for new descriptive paths, preserve originals and required technical names, and follow the [assessment layout](../../docs/ASSESSMENTS.md) for grades.


Si se consultó contenido del mapa, el agente principal aplica al cierre la [mejora continua](../../docs/MAPA-DOCENTE.md#mejora-continua) según la modalidad del curso. No repetirla al orientar, mantener el mapa o mostrar vistas.
