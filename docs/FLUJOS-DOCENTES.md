# Continuidad entre tareas docentes

Consulta la [guía visual de los procesos](ESQUEMAS-PROCESOS.md) para ver entradas,
revisiones, resultados y controles de Moodle en cada recorrido.

Cuando el profesor use otro campus, adaptar el recorrido con la [guía de otros LMS](OTROS-LMS.md).
Explicar las equivalencias del proceso sin ofrecer el GIFT ni la hoja de Moodle como archivos compatibles.

El profesor puede conversar sin conocer los nombres de las skills. El agente
respeta el idioma del encargo. Si el docente pide inglés técnico claro o español
conciso, la skill correspondiente redacta la prosa indicada dentro de esa misma
tarea. Conserva rigor, términos, citas y restricciones. [Idiomas y estilos](LANGUAGES.md).

## Antes y después de trabajar con materiales

Invocar [Proyecto docente, revisión de coherencia](../skills/proyecto-docente-revision-coherencia/SKILL.md) al primer uso del curso en cada sesión y antes de utilizar fuentes persistentes. El agente principal reúne los hallazgos de las skills implicadas y reutiliza comprobaciones vigentes. Aplicar el [procedimiento](COHERENCIA.md) sin trabajos en segundo plano. La ayuda y las consultas de solo lectura conservan los archivos intactos. Una conversación con adjuntos suficientes puede continuar sin inicializar el curso.

Empezar por `coherence-check RUTA` sin opciones. Avisar siempre de los cambios y de qué se va a procesar. Advertir antes de una posible demora. Con escritura autorizada en gestión, usar `--sync` para conciliar datos técnicos. Acotar al material pertinente con `--scope`. Antes de corregir o preparar feedback, contrastar la [convocatoria](CONVOCATORIAS.md). Resolver las dudas relevantes con el docente. Evitar el uso de una fuente que se sabe desactualizada. Continuar con las partes independientes. Reservar `catalog-sync` para cuando también esté autorizado el mantenimiento de enlaces y vistas.

Tras crear un material en el espacio de producción, registra el conjunto y sus dependencias en el catálogo. Si el profesor pide incorporarlo a la asignatura, verifica el destino, aplica el plan de consolidación y atiende las incorporaciones y dependencias señaladas en el mismo encargo. Pide permiso para actualizar las páginas pertinentes de una wiki existente, sus referencias y vistas si el encargo no lo incluye. Si el corpus acordado excluye el destino, informa antes de ampliarlo. Una wiki nueva requiere un encargo de creación. Los datos del espacio de entregas solo se usan en el lote correspondiente.

## Ayuda inline en cualquier punto

Ante dudas de uso del plugin o del proyecto, preguntas sobre posibilidades,
archivos, resultados o siguientes pasos, invocar siempre
[Proyecto docente: ayuda](../skills/proyecto-docente-ayuda/SKILL.md) antes de
responder. Aplicarla también al preparar la orientación al cierre de cualquier
skill. No limitarse a ofrecer que el profesor la pida ni exigir que conozca su
nombre. La propia ayuda no se invoca a sí misma; una aplicación por respuesta
reúne dudas y sugerencias sin cierres encadenados.

Recuperar el contexto disponible de la conversación: objetivo, decisiones,
restricciones, resultados y dudas pendientes. Contrastar el estado mínimo útil
en instrucciones, configuración, índices y registros pertinentes; reutilizar
comprobaciones vigentes de la misma tarea. No leer todo el corpus ni datos
estudiantiles para orientar. Si no se conoce la raíz, preguntar por ella solo
cuando la duda dependa de sus archivos; resolver lo independiente con el contexto.
No presentar como comprobado el historial o estado al que no se tiene acceso.

Contestar la duda antes de ofrecer opciones. Proponer de una a tres solo cuando
ayuden, con entradas pendientes y ejemplos ajustados al curso. Una consulta de
ayuda no cancela el trabajo en curso: continuar el encargo ya autorizado y no
iniciar tareas nuevas solo por sugerirlas. Las preguntas disciplinares siguen
los flujos de contenido; esta ayuda trata el uso y la continuidad del proyecto.

## Recorridos

```text
Iniciar el curso → Crear el mapa → Consultar o visualizar → Elegir un recorrido

Actividad → Preparar recepción → Recibir entregas y CSV → Evaluar → Revisar notas y comentarios para Moodle
Banco de preguntas → Modelos impresos y GIFT → Preparar Moodle por modelo → Revisar feedback → Devolver comentarios y comprobar notas

Apuntes y diapositivas visuales individuales: opciones complementarias
```

Las flechas expresan opciones de continuidad. No autorizan a ejecutar tareas
que el profesor no haya pedido. Invocar la ayuda de solo lectura para orientar
forma parte de responder; no equivale a iniciar la tarea sugerida. Un encargo que ya incluye varios pasos permite
completarlos sin preguntar de nuevo; comunicar después los siguientes pasos
pendientes, sin repetir sugerencias durante cada suboperación interna. La
visualización que forma parte de crear el mapa sigue siendo parte de ese encargo.

Un mapa es recomendable para recuperar conocimiento, pero no es requisito para
una tarea con adjuntos suficientes. Respetar la decisión de trabajar sin fuentes
o sin mapa; no insistir en una opción que el profesor ya haya descartado.

## Qué comprobar antes de recomendar

Consultar la conversación, la configuración y únicamente los índices o registros
pertinentes. Una carpeta existente, su nombre, una fecha o la palabra «final» no
acreditan un resultado completo. No leer recursivamente el curso ni abrir
entregas personales solo para orientar.

| Resultado posible | Evidencia mínima útil para la recomendación |
| --- | --- |
| Curso preparado | Configuración legible, estructura declarada e instrucciones presentes; distinguir fuentes pendientes. |
| Mapa existente | Índice registrado y accesible; consultar incidencias y registro para saber si necesita actualización. |
| Actividad preparada | Registro de actividad con versión y archivos asociados existentes; estado común coherente con el alcance. |
| Banco utilizable | Entrada del catálogo, GIFT y metadatos localizados; validación y revisión suficientes para lo que se propone. |
| Modelos preparados | Manifiesto del cuestionario, modelos y snapshots correspondientes; un HTML no acredita PDF disponible. |
| Recepción preparada | LEEME del lote y carpeta `recibidos/entregas/` y destino de corrección según la vía; no acredita trabajos recibidos. |
| Lote recibido | Lote e identificación explícitos; no darlo por corregido porque exista `correccion/`. |
| Corrección o feedback generado | Informe de ejecución e incidencias, archivos resultantes y correspondencia con actividad, convocatoria o manifiesto. Un CSV no prueba importación en Moodle. |

El estado común no demuestra por sí solo calidad didáctica, vigencia ni identidad
entre versiones. Si solo hay un indicio, comprobar el registro o archivo mínimo
que resuelva la duda; si no se puede comprobar, presentar la opción como
condicional. No afirmar ausencia simplemente porque no se haya consultado algo.

## Cierre de cada encargo

Después de entregar el resultado, invocar la ayuda contextual para proponer
de uno a tres pasos pertinentes, sin duplicar la ayuda si ya se aplicó en esa respuesta. Cada
propuesta debe relacionarse con lo que se acaba de hacer e incluir, si falta, la
entrada necesaria y una petición breve que el profesor pueda usar. Mantener las
sugerencias fuera de los documentos que se van a entregar al alumnado. En una
corrección breve, basta una frase final; no añadir un menú completo.

- **Tras iniciar:** preguntar si desea crear el mapa con todo el material docente admisible y explicar cómo excluir fuentes. Respetar decisiones previas. Con mapa válido, ofrecer consultarlo o visualizarlo.
- **Tras crear, consultar o visualizar el mapa:** ofrecer la actividad o el banco
  pertinente; apuntes y diapositivas visuales individuales son otras opciones.
- **Tras una actividad:** ofrecer preparar `Entregas/<actividad>/<convocatoria>/`
  con el mismo identificador, subcarpeta para entregas y LEEME desde la
  [plantilla](../templates/recepcion-actividad.md). Si ya está preparado, mostrar
  dónde colocar trabajos y CSV; si ya hay un lote recibido e identificado,
  ofrecer corregirlo con su enunciado y rúbrica. No repetir la oferta aceptada.
  Para notas importables hacen falta también el CSV Moodle y sus columnas.
- **Tras un banco:** ofrecer modelos impresos, indicando los datos que falten:
  título, cobertura, número de preguntas y modelos, tipos y dificultad.
- **Tras los modelos:** ofrecer una [guía paso a paso](MOODLE.md#preparar-moodle-por-modelo) para que el profesor configure cada modelo en Moodle.
  Después de la evaluación, proponer feedback a partir del detalle por pregunta,
  el manifiesto y la hoja de calificaciones. Una nota global no basta.
- **Tras corregir o generar feedback:** priorizar incidencias y revisión del CSV
  para importar. En cuestionarios ofrecer el mismo [acompañamiento](MOODLE.md#acompañamiento-en-moodle) para la exportación y la devolución de comentarios. Si ayuda, ofrecer materiales o actividades de refuerzo
  a partir de dificultades agregadas, sin trasladar datos personales a la wiki.
- **Tras apuntes o imágenes:** proponer una actividad, un banco o el complemento
  pertinente. Si solo se produjo un prompt, indicar antes la imagen pendiente.

Cuando exista una salida válida para el mismo objetivo y versión, ofrecer usarla,
revisarla o actualizarla en lugar de sugerir crear otra. La existencia de un banco
sobre otro tema o de modelos de otra convocatoria no completa el flujo actual.
Evitar proponer de nuevo pasos que ya estén incluidos en el encargo en curso.

Las diapositivas de este plugin son imágenes visuales individuales producidas
por `infografias-didacticas-creacion`. No prometer una presentación editable. Apuntes,
PDF e imágenes dependen de las capacidades disponibles y deben comunicarse según
lo realmente generado y revisado.

## Casos de revisión del comportamiento

Estos casos sirven para revisar las instrucciones; no son pruebas reales de un
anfitrión ni garantizan por sí solos el comportamiento de un modelo.

| Situación | Cierre esperado |
| --- | --- |
| Curso nuevo, fuentes elegidas, mapa vacío | Recomendar crear el mapa; no afirmar que ya existe ni ejecutarlo automáticamente. |
| Actividad completa, recepción sin preparar | Ofrecer preparar el lote; crearlo solo si se acepta o ya forma parte del encargo. |
| Recepción preparada y vacía | Mostrar rutas para entregas y CSV, sin afirmar recepción ni corrección y sin recrear el lote. |
| Profesor acepta preparar recepción | Reutilizar ID y convocatoria; crear carpetas y LEEME con enlaces reales, sin CSV ficticios. |
| Lote recibido con hoja Excel | Conservar el original. Usar solo las cabeceras del Excel del libro y un listado independiente. Generar los dos CSV según [Libro acumulativo](CALIFICACIONES.md#libro-acumulativo). |
| Corrección y CSV pedidos juntos | Ejecutar ambos pasos cuando existan las entradas; no exigir otro encargo para exportar. |
| `correccion/` existe pero está vacía | No dar por corregido el lote; verificar el informe mínimo o decir que la corrección no está comprobada. |
| Banco válido y modelos de la misma versión presentes | Ofrecer revisar esos modelos; con resultados detallados, manifiesto y hoja, ofrecer feedback. |
| Solo una nota global y un PDF antiguo | Explicar que faltan detalle y correspondencia con manifiesto antes del feedback conceptual. |
| Profesor pide una actividad y después su banco | Completar ambos pasos autorizados; sugerir modelos al final sin pedir repetir el encargo. |
| Profesor pide gallego y ya hay apuntes | Respetar idioma y ofrecer revisar los apuntes pertinentes; no traducirlos automáticamente a español. |

## Casos de revisión de la ayuda inline

Revisión de instrucciones, no prueba real de activación en un anfitrión:

| Mensaje y contexto | Comportamiento esperado |
| --- | --- |
| «¿Y ahora?» tras crear un banco válido | Invocar ayuda, reutilizar el banco y la cobertura conocidos, verificar si hay modelos de esa versión y orientar sin crear otros. |
| «¿Para qué sirve este JSON?» durante modelos | Invocar ayuda, identificar el archivo concreto en el contexto y explicar su función; no empezar el flujo desde cero. |
| «¿Qué puedo hacer?» sin raíz identificada | Dar opciones condicionadas según la conversación y pedir raíz solo para comprobar un curso concreto. |
| Ya se eligió trabajar sin mapa y se pide orientación | Respetar la decisión; no insistir en crear mapa ni repetir la pregunta de fuentes. |
| Hay carpeta de modelos pero no manifiesto comprobado | Verificar el indicio mínimo y explicar lo desconocido; no afirmar que hay PDF listo. |
| «No entiendo cómo calculaste esta media» | Mantener el flujo disciplinar de contenido; usar ayuda solo si también hay una duda de uso o continuidad del plugin. |
| «Explica este archivo y continúa con el modelo que acordamos» | Aplicar ayuda una vez, resolver la duda y continuar el encargo ya autorizado sin pedir repetirlo. |
