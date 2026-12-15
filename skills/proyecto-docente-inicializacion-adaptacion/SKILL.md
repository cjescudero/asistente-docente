---
name: proyecto-docente-inicializacion-adaptacion
description: "Use for course setup, tool checks, installation guidance and adaptation, including requests to reorganise the course or to move or rename an original course file or folder. Reply in the user's language from the first message. Show exact paths and wait for approval before moving originals. “Set up my course” starts in English and keeps originals in place. Usar para iniciar o adaptar un curso, comprobar herramientas y ayudar a instalar las necesarias, asignar carpetas, habilitar notas y cuando se pida reorganizar, mover o renombrar originales del curso. Responder en el idioma de la petición desde el primer mensaje y esperar confirmación explícita de las rutas de cada traslado."
---

# Proyecto docente: inicialización y adaptación

## First response and original files

Choose the conversation language from the teacher's request before sending any visible text. Follow an explicit language preference from the teacher if one applies. “Set up my course” means English from the first progress update through questions, proposals and the final response, even when the course files, filenames or skill instructions are in Spanish. Carry the chosen language into related skills. Apply the [language settings](../../docs/LANGUAGES.md) separately to generated materials.

Before moving or renaming any original, display the exact source and destination for each proposed move, ask for explicit approval and end the turn. Do this even when the initial request supplies both paths. Apply only the moves covered by the teacher's subsequent reply. If the teacher changes a destination, show the revised move and wait for approval of that move.

Elige el idioma a partir de la petición antes de enviar el primer mensaje visible. Úsalo también en los avisos de progreso, las preguntas y el cierre. El idioma de las fuentes y de los nombres de carpeta puede ser distinto. «Inicia mi proyecto docente» empieza en español. Para mover o renombrar cualquier original, muestra los orígenes y destinos exactos, pregunta si los aprueba y termina el turno. Ejecuta solo los traslados que cubra la respuesta posterior.

Inspect the course folder using file tools. Use the [portable layout](../../docs/PORTABLE.md) for newly created paths, including when adapting a folder that already contains course materials. Keep existing folders at their exact paths. Follow the [setup and verification procedure](../../docs/PORTABLE.md#adaptar-una-carpeta-con-materiales) for a mixed layout, using a verified Python interpreter or the file-based fallback. Pass a requested persistent material preference via `--output-language en|es` when using `init-project`. Use the [English course profile](../../templates/en/course-profile.md) when appropriate.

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

## Reconocer el curso y acordar los espacios

[Definición, planificación y evaluación / Activity lifecycle](../../docs/ACTIVIDADES.md#definición-planificación-y-evaluación). Identifica las tres ubicaciones por actividad. Antes de consolidar, revisa `course_review` y separa los datos de la edición sin mover originales automáticamente.

Identify all three locations per activity. Review `course_review` before promotion and isolate course-specific records without automatically moving originals.

1. Leer las instrucciones existentes e identificar la raíz de la asignatura. Inspeccionar carpetas y archivos sueltos. Si hay materiales preexistentes y el docente aún no ha elegido cómo organizarlos, preguntar antes de aplicar la inicialización. «¿Prefieres dejar los materiales donde están o que te proponga cómo ordenarlos según la estructura de carpetas del plugin?». En inglés, «Would you prefer to keep your materials where they are, or review a proposal to organise them using the plugin’s folder layout?». Esperar la respuesta antes de aplicar la estructura. En una carpeta vacía, proponer la estructura habitual sin esta pregunta.
2. Aplicar el [contrato de organización](../../docs/PROYECTO-DOCENTE.md). Distinguir las rutas existentes que se reutilizan de las nuevas que se proponen. Para las nuevas usar minúsculas ASCII y guiones, también al adaptar un curso con materiales. En español, usar `03-material-generado-ia/`, `04-evaluaciones/` y `gestion-del-proyecto/` para los espacios que falten. Dentro de evaluaciones, proponer la ruta por modalidad y actividad según [ASSESSMENTS.md](../../docs/ASSESSMENTS.md). Si se necesita una carpeta descriptiva para documentación nueva, `proyecto-docente/` sigue la misma convención. Conservar la configuración, las instrucciones del docente y el nombre y visibilidad de la gestión ya existente. Presentar la previsualización y consultar conflictos.
3. Acordar las raíces y exclusiones que podrán alimentar la wiki. Admitir la selección aplazada. En todos los recorridos, incluso por enlaces, mantener fuera las notas de trabajo del profesor, entregas, correcciones, datos personales, gestión y salidas pendientes de consolidación. Una tarea puntual puede utilizar un material generado como entrada expresa sin incorporarlo a la wiki.
4. Una vez comprobadas las asignaciones, reconciliar con `catalog-sync` el material existente de las raíces acordadas que abarca el encargo. Usar `--scope` si la revisión es parcial. Revisar las incidencias del comando. Analizar agrupaciones temáticas antes que archivos sueltos y reservar las confirmaciones de clasificación para decisiones del docente. El inventario registra identidades y versiones. Seleccionar fuentes para el mapa y declarar una fuente leída son decisiones distintas.

Si el docente elige **conservar**, reutiliza las rutas y deja los archivos sueltos en su lugar. Crea solo los espacios de trabajo acordados que falten. Si elige **reorganizar**, prepara una propuesta basada en el árbol portable. Identifica qué carpetas, archivos o unidades completas se quedarían en su sitio y cuáles cambiarían de ubicación. Incluye los pares origen–destino, las colisiones y las dependencias afectadas. Elegir reorganizar autoriza a preparar la propuesta. Cada traslado requiere la aprobación posterior de sus rutas concretas. El docente puede aceptar solo una parte.

Para una propuesta nueva en español, muestra el árbol completo de la [estructura numerada](../../docs/PROYECTO-DOCENTE.md#propuesta-de-estructura-numerada-en-español), incluidas las subcarpetas y su uso. Aplica la misma referencia si el docente pide ese esquema para un curso existente. En la estructura nueva, `alumnado/` y `salidas-de-campo/` van directamente en `02-organizacion-curso-academico/`. Si hay que trasladar originales, enseña y somete a aprobación cada par de origen y destino.

En una carpeta vacía con Python comprobado, previsualiza con `python -m docencia.portable RUTA --language es` y añade `--apply` tras la aprobación. Si ya hay materiales y aún no hay configuración, usa `init-project --portable --spaces` con las asignaciones acordadas. Si el curso ya está configurado, reutiliza sus rutas y configuración. Usa la migración solo para traslados aprobados. Si falta Python o falla al arrancar, sigue la [preparación mediante archivos](../../docs/PORTABLE.md#iniciar-con-herramientas-de-archivos).

For new English courses, use `02-course-management/student-records` and `02-course-management/field-trips`. Keep existing paths and privacy exclusions.

## Añadir un cuaderno docente a petición

Para ideas de clase, propuestas de examen o planificación personal, explicar la opción «Notas del curso». Dar de alta el espacio solo si el docente lo pide. Reutilizar el nombre y la carpeta que indique o usar `Notas del curso/` si prefiere una carpeta nueva con el nombre recomendado. En un curso configurado conservar los tres espacios existentes y la selección de fuentes. Aplicar las opciones del [contrato del curso](../../docs/PROYECTO-DOCENTE.md#guardar-ideas-y-borradores-del-profesor).

Mantener las notas accesibles para la edición del profesor y fuera del catálogo ordinario, el mapa y las vistas del alumnado. Para organizar ideas, proponer una agrupación por temas o por finalidad y conservar los archivos en su ubicación hasta recibir una petición concreta. El nombre de la carpeta expresa su uso editorial. Los permisos efectivos dependen del almacenamiento.

Si se pide consolidar una nota, identificar el documento elegido, revisar su contenido para el destino y la audiencia acordados, y comprobar colisiones antes de incorporarlo al espacio de referencia. Registrar la incorporación como material del profesor y comprobar la selección para la wiki. La promoción por identificador del catálogo corresponde a las producciones de IA ya inventariadas.

## Organizar, reclasificar y consolidar

Para ordenar materiales dentro de los espacios asignados, reconciliar el catálogo y preparar un plan por identidad con `organize-plan`. Tras aprobar los pares concretos, ejecutar la selección correspondiente con `organize-apply`. Para cambiar las propias raíces o sus asignaciones, aplicar el [procedimiento de migración](../../docs/PORTABLE.md#migración-de-un-curso-v4). Si el docente solo quiere crear carpetas de categorías vacías, acordar sus nombres y conservar los materiales donde están. Si faltan las utilidades, dejar el traslado pendiente. Comprobar el informe y los enlaces. Reanudar una operación interrumpida con su mismo plan y el alcance ya aprobado.

Solo promover material generado por decisión expresa del docente. Mantener el origen IA y el identificador. Comprobar la selección y actualizar los derivados que correspondan. Si ya existe una wiki, revisar los cambios pendientes según la [skill del mapa](../mapa-docente-creacion-visualizacion/SKILL.md). Ante un nuevo original preservar su árbol, identificarlo en el catálogo y revisar únicamente las síntesis que lo requieran.

## Cierre y anfitriones

Si se solicita la adopción de un curso anterior, explicar las correspondencias y preservar los originales, instrucciones y cuestionarios congelados. Tras aceptar la propuesta usar `--adopt-v3` y reconciliar el catálogo. Repetir la inicialización sin esa decisión conserva el curso.

Antes de declarar el curso preparado, comprueba el código de salida, el JSON y los cambios reales. Una salida vacía, un fallo o una propuesta pendiente requieren comprobar lo que se escribió antes de reintentar o continuar mediante archivos. Ejecuta `check-project` después de aplicar y revisa sus avisos. Si trabajaste sin Python, vuelve a leer `AGENTS.md` y la configuración, comprueba las rutas acordadas y aclara que la validación de la CLI y el catálogo siguen pendientes si no se ejecutaron. Comprueba también que el anfitrión pueda leer las instrucciones del curso.

Indicar las carpetas asignadas, las funciones verificadas, las instalaciones realizadas y las decisiones o limitaciones pendientes. Invocar la ayuda inline para orientar el cierre. Si falta el mapa y el docente aún no ha decidido, preguntar «¿Quieres que cree un mapa docente para localizar y reutilizar los materiales en las próximas tareas? Incluiré todo el material docente admisible de las carpetas acordadas. Puedes indicar qué excluir. Las exclusiones reducen la cobertura del índice y pueden hacer más lenta la búsqueda». En inglés, “Would you like me to create a course map to find and reuse materials in future tasks? I’ll include all eligible teaching materials in the agreed folders. You can specify exclusions, which may make searches slower or less complete.”

Al ofrecer el mapa, explicar la [mejora continua](../../docs/MAPA-DOCENTE.md#mejora-continua). «Por defecto guardaré propuestas para revisarlas juntas. ¿Prefieres que consulte cada mejora o que incorpore automáticamente las que se puedan verificar sin dudas?» / “By default I’ll collect suggestions for batch review. Would you prefer to approve each change or automatically incorporate verified, unambiguous improvements?” No exigir otra respuesta para usar la modalidad acumulativa. Respetar la elección previa. Guardar la elección con `init-project --wiki-mode cumulative|manual|automatic` sobre el curso o el campo `wiki_mode` al preparar archivos. Nunca deducir autorización automática de un sí a crear el mapa.

Mostrar las rutas reales y respetar cualquier selección previa. Esperar la respuesta. Si acepta, guardar el alcance acordado y pasar a [crear el mapa](../mapa-docente-creacion-visualizacion/SKILL.md). Si faltan materiales, explicar qué falta y aplazar la creación. Si declina o lo deja para después, cerrar sin crear el mapa ni insistir. Si ya existe, comprobar su cobertura según las instrucciones del proyecto.

En cursos con carpetas numeradas, consultar los espacios y la selección del JSON. Localizar la carpeta de gestión existente como `gestion-del-proyecto/`, `project-management/`, `Archivos de gestión del proyecto/` o `Gestión del proyecto/`, también cuando esté oculta en Finder.

En cursos portables aplica la [convención de nombres](../../docs/PORTABLE.md) a las nuevas rutas descriptivas y consulta los espacios configurados. Conserva los originales y los nombres técnicos obligatorios. Para calificaciones sigue la [organización por modalidad](../../docs/ASSESSMENTS.md).
In portable courses use [portable names](../../docs/PORTABLE.md) for new descriptive paths, preserve originals and required technical names, and follow the [assessment layout](../../docs/ASSESSMENTS.md) for grades.


Si se consultó contenido del mapa, el agente principal aplica al cierre la [mejora continua](../../docs/MAPA-DOCENTE.md#mejora-continua) según la modalidad del curso. No repetirla al orientar, mantener el mapa o mostrar vistas.
