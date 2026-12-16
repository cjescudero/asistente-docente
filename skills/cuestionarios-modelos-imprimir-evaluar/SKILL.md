---
name: cuestionarios-modelos-imprimir-evaluar
description: "Combinar bancos GIFT de materiales o actividades para preparar modelos de cuestionario equilibrados, PDF de estudiante, solucionarios y un único GIFT ofuscado con una categoría por modelo. Usar también para preparar Moodle con modelos existentes, importar GIFT ofuscado y ordenar el cuestionario según el papel. Usar también con un único banco. No inventar preguntas durante la composición ni importar automáticamente en Moodle. Build balanced printable quiz forms, teacher keys and one masked Moodle GIFT file with a category per form from question banks. E.g. “Prepare four printable quiz forms” or “Guide me through setting up these quizzes in Moodle.”"
---

# Cuestionarios: creación de modelos para imprimir y evaluar

Follow the [language settings](../../docs/LANGUAGES.md) for this task. Example request: **“Prepare four printable quiz forms.”**

Generar todos los derivados desde una única representación ordenada del modelo: pregunta impresa, opción visible, puntuación y correspondencia Moodle deben coincidir.

Si el docente pide expresamente [español conciso](../espanol-conciso-redaccion/SKILL.md) o [inglés técnico claro](../ingles-tecnico-claro-redaccion/SKILL.md), invocar la skill elegida y aplicarla al texto indicado dentro de este encargo. Una preferencia expresa para el curso rige en el idioma correspondiente.

## Puntuaciones e instrucciones

Aplicar el [criterio de puntuación predeterminado](../../docs/PUNTUACION-CUESTIONARIOS.md):
opción única +1/−0,5; múltiple +1/N por correcta y −1/L por incorrecta;
verdadero/falso y numéricas +1/0; emparejamiento proporcional por pares.
Blancos: 0. Respetar indicaciones distintas del profesor y comprobar pesos
explícitos de bancos aportados antes de adaptarlos. Verificar las limitaciones de
Moodle descritas en la referencia: sí admite pesos negativos en GIFT; distinguir
la deducción por opción del mínimo efectivo de la nota total de la pregunta.
Conservar los pesos acordados y comprobar el comportamiento antes del uso. En el papel, separar la cabecera y explicar el tipo y la puntuación
real de cada pregunta, sin soluciones ni una instrucción universal de opción única.
Las advertencias técnicas y decisiones pendientes de Moodle son solo docentes;
no imprimirlas como instrucciones del alumnado.

## Preparar Moodle con modelos impresos

Si el profesor utiliza [otro LMS](../../docs/OTROS-LMS.md#recoger-respuestas-de-un-modelo-impreso), guiar la prueba de dos preguntas con la ayuda del proyecto. Comprobar la equivalencia del modelo, el orden, la puntuación y la exportación antes de habilitarlo. Reservar las instrucciones siguientes para Moodle.

Si ya existen modelos, pasar directamente al [acompañamiento en Moodle](../../docs/MOODLE.md#acompañamiento-en-moodle) y [preparar cada modelo](../../docs/MOODLE.md#preparar-moodle-por-modelo) sin regenerar el cuestionario. El profesor realiza cada operación en Moodle. Indicarle un solo paso, explicar el resultado esperado y esperar su confirmación antes de continuar. No ofrecer realizar las operaciones en su nombre.

Generar un solo `moodle.gift` por cuestionario, con una directiva `$CATEGORY:` por modelo. Guiar al profesor para importarlo **una sola vez** con **Obtener categoría del archivo**. Revisar recuentos en todas las categorías antes de crear una actividad por modelo. Ante incidencias, comprobar qué se importó para evitar duplicados. Para lotes existentes seguir las rutas reales del manifiesto.

Usar `check-moodle` para contrastar el GIFT ofuscado y las referencias en el orden observado. Comprobar categoría, actividad oculta por modelo, orden de posiciones, opciones sin barajar, revisión, puntuaciones y vista del alumnado frente al papel. Si hay discrepancias, guiar al profesor para que las corrija y repita la verificación antes de habilitar el cuestionario. Mantener el estado por modelo sin divulgar datos académicos.

## Contexto del proyecto

Invocar la [revisión de coherencia](../proyecto-docente-revision-coherencia/SKILL.md) antes de componer modelos. Revisar la vigencia de las familias elegidas y sus fuentes. Apartar las dudosas y consultar si ya no se cumplen las cuotas. Registrar dependencias al cerrar. Para modelos utilizados, comprobar la [versión de la convocatoria](../../docs/CONVOCATORIAS.md) y el manifiesto original. Ofrecer conservarlos al confirmar su uso sin modificar ni reconstruir modelos ya distribuidos.

Resolver las rutas desde los espacios asignados del curso. Los nombres de carpeta de los ejemplos corresponden a la configuración inicial. Si hay varias raíces posibles, reutilizar la decisión del encargo o preguntar por el destino. Consultar el catálogo por identidad y versión cuando el trabajo dependa de materiales persistentes.

Aplicar el [contrato común del proyecto](../../docs/PROYECTO-DOCENTE.md) solo en
lo necesario para el encargo: respetar selección y exclusiones, consultar el
índice del mapa existente y comprobar las entradas requeridas. Un texto o
adjuntos suficientes permiten avanzar sin exigir una wiki ni carpetas llenas.
No incorporar entradas de este encargo al corpus automáticamente.

Ante dudas sobre el uso, flujo, archivos o resultados del plugin, o preguntas
sobre siguientes pasos y posibilidades, invocar
[Proyecto docente: ayuda](../proyecto-docente-ayuda/SKILL.md) antes de responder.
Transferirle el objetivo, las decisiones conocidas y los resultados de esta tarea;
tras resolver la duda, retomar el encargo ya autorizado.

En `curso-v4`, guardar cada cuestionario en `Material generado por IA/cuestionarios/<id>/`, con modelos
imprimibles en `alumnado/`, solucionarios y GIFT en `docente/`, y selección,
manifiesto, informe y bancos congelados en `_datos_internos/`. Mantener
`_datos_internos/material-docente.json` y `LEEME.md` con el estado visible.
Preparar `_datos_internos/seleccion.json` antes de generar y conservar allí la
única copia congelada. La carpeta solo puede contener esa selección previa; el
generador rechaza cualquier modelo o resultado preexistente. Leer
`questionnaire_paths.created` en la configuración para resolver el destino real.
Respetar los destinos explícitos acordados con el docente dentro del contrato.

## Acordar modelos, preguntas y duración

Usar **cuatro modelos por defecto**, salvo que el profesor indique otro número.
No volver a preguntar cantidades ya fijadas. Antes de componer, identificar los
temas o actividades solicitados y las familias, conceptos y dificultades
realmente disponibles. Proponer una cantidad de preguntas por modelo y explicar
su reparto según variedad, relevancia y complejidad; las variantes no cuentan
como conceptos adicionales. Presentar la cobertura y el posible solapamiento
entre modelos, sin prometer diversidad que el fondo no permita.

Acompañar la propuesta de una **duración estimada** con sus supuestos: tiempo de
lectura, razonamiento o cálculo por tipo de ítem y margen de revisión. Cuando el
registro en Moodle tenga lugar al final, indicarlo por separado. Es una
estimación docente ajustable, no una medición ni una regla universal de minutos
por pregunta. Priorizar el límite temporal indicado y explicar qué cobertura
se pierde al reducir el número. Permitir al profesor cambiar cantidad, duración
o reparto y actualizarlos conjuntamente antes de generar. Si falta información
para estimar, señalarla y pedir solo la necesaria.

Seleccionar preguntas principales diferentes entre modelos cuando el fondo y
las cuotas lo permitan. Cuando una familia deba reutilizarse, preferir una
variante distinta y equivalente. Nunca incluir dos variantes de la misma
principal dentro de un modelo. Comparar tanto familias como variantes en el
informe; diferencias de letras u orden no equivalen a preguntas distintas.
No generar nuevas preguntas silenciosamente durante la composición.

## Categorías para importar en Moodle

Usar `$course$/top/RespuestasCuestionariosOffline/<título>/Modelo 01`,
`Modelo 02`, etc. El título es el nombre del cuestionario, no la materia ni la
categoría original del banco. Los modelos del PDF y las categorías comparten el
nombre visible; el manifiesto registra `name`, `moodle_category` e ID técnico.
Conservar el ID técnico para cruzar resultados; no confundirlo con el nombre visible.
El GIFT conserva pesos negativos, orden y etiquetas ofuscadas. Mantener títulos
internos únicos por modelo aunque el enunciado visible sea «Pregunta 01».
Al importar, usar las categorías especificadas en el archivo y comprobar el árbol
resultante antes de crear los cuestionarios. No se suben ni publican automáticamente.

## Diseño del documento imprimible

Usar una cabecera compacta: título a la izquierda, modelo a la derecha y campos
para apellidos y nombre y email en dos columnas. Separar las instrucciones con
una línea fina. Tipografía sans serif legible, contraste apto para impresión en
blanco y negro y espaciado regular. En cada pregunta, mostrar número a la izquierda
y tipo a la derecha; rodear las letras con círculos para respuesta única o
verdadero/falso y cuadrados para múltiple. En numéricas, dejar espacio de escritura.
Mantener pregunta y opciones juntas cuando quepan en una página. Inspirarse en la
composición, sin copiar contenidos ni incorporar archivos privados al plugin.
Antes de entregar, revisar visualmente el PDF, los pesos reales y las instrucciones
acordadas; resolver con el docente cualquier mínimo de puntuación pendiente.

## Flujo

1. Recuperar lo ya conocido y preguntar únicamente por lo que falte: título, temas o actividades que evaluar, número de preguntas y modelos, tipos admitidos, dificultad y restricciones. Aplicar los cuatro modelos predeterminados y proponer la cantidad y duración conforme al apartado anterior; no asumir una asignatura técnica.
2. Localizar los bancos asociados a esos materiales en el [catálogo](../../docs/BANCOS.md), validar sus archivos y leer sus objetivos y metadatos. Preparar un reparto de cobertura y dificultad común a todos los modelos y presentarlo al profesor antes de generar. Un banco anterior puede usarse como entrada única; si faltan metadatos, solicitar completarlos antes de prometer equilibrio por contenido o dificultad.
3. Comprobar disponibilidad para cada cuota. La selección debe ser reproducible mediante semilla, sin duplicados dentro de un modelo y con preferencia por familias menos usadas, variantes menos usadas y menor solapamiento. El informe expresa el equilibrio y reutilización obtenidos; no afirmar que sean un óptimo matemático. Ante un fondo insuficiente, proponer ajustar el reparto o ampliar bancos con la skill correspondiente. No relajar cuotas ni inventar preguntas durante la composición.
4. Preparar una salida nueva fuera del plugin y usar `build-cuestionarios` con el catálogo y la selección acordados conforme a [Bancos y composición](../../docs/BANCOS.md). En `curso-v4`, guardar la selección en `<cuestionario>/_datos_internos/seleccion.json` y añadir `--layout curso-v4`; conservar las rutas relativas del manifiesto. Se conserva la entrada de un GIFT: `python "$ASISTENTE_DOCENTE/scripts/docencia.py" build-cuestionarios banco.gift --metadata metadatos.json --output Material generado por IA/cuestionarios/cuestionario-01 --title "Cuestionario de fuentes" --models 4 --questions 5 --seed 42 --layout curso-v4`. Para catálogo, indicar además `--catalog <ruta>` y `--selection Material generado por IA/cuestionarios/cuestionario-01/_datos_internos/seleccion.json`. Resolver entradas y salidas en el curso; no reorganizar archivos después de generar el manifiesto.
5. Conservar todos los bancos utilizados congelados, sus huellas, metadatos y manifiesto junto con los modelos. La procedencia distingue banco y pregunta original aunque dos bancos reutilicen un mismo título GIFT. No reconstruir categorías, numeración, opciones ni pesos por semejanza de texto o leyendo solo un PDF.
6. Revisar cada modelo: número y orden de preguntas, letras, unidades, fórmulas, saltos de página y legibilidad. Contrastar papel, solucionario y GIFT con el manifiesto. La respuesta correcta debe permanecer en su posición, también en verdadero/falso y selección múltiple.
   Aplicar la [revisión cruzada de los enunciados](../../docs/ACTIVIDADES.md#revisión-cruzada-de-los-enunciados) a todas las preguntas y opciones de cada modelo final, incluso entre bancos distintos. Si hay una pista, buscar otra selección reproducible que respete las cuotas y las familias. Regenerar juntos los derivados y revisar de nuevo los modelos. Si no se puede resolver, identificar el modelo y las preguntas afectadas y proponer alternativas al profesor. Conservar los bancos y las versiones congeladas.
7. Entregar PDF de estudiante y solucionario en archivos claramente separados, GIFT ofuscado, manifiesto e informe de cobertura, dificultad y reutilización. Los HTML son derivados útiles para inspección; `--html-only` no completa una petición de PDF.
8. Ofrecer al docente la guía paso a paso para configurar Moodle con estos modelos.

## Límites que conservar

- El GIFT ofuscado muestra únicamente números y etiquetas de respuesta. El archivo sigue conteniendo pesos y claves para Moodle; es material docente, no un archivo para entregar a estudiantes.
- En verdadero/falso se generan dos opciones de selección única en el orden impreso. En preguntas numéricas se conserva entrada numérica, valor esperado y tolerancia; no inventar letras para ellas.
- Emparejamiento queda fuera del flujo ofuscado de esta versión. Revisar y comunicar los identificadores excluidos antes de dar la selección por válida.
- Tras aplicar el cuestionario, el feedback debe usar su manifiesto y snapshot, aunque el banco de trabajo haya cambiado.
- La ofuscación reduce la información mostrada en pantalla; no demuestra por sí sola ausencia de consulta externa o de uso de IA.

Consultar [uso](../../docs/USO.md) para rutas, dependencias y comprobaciones. Para resultados posteriores, usar [generar feedback](../cuestionarios-observaciones-calificaciones-alumnado/SKILL.md).

## Sugerir el siguiente paso

Invocar [Proyecto docente: ayuda](../proyecto-docente-ayuda/SKILL.md) para preparar
el [cierre contextual de los flujos](../../docs/FLUJOS-DOCENTES.md), una sola vez
por respuesta y reutilizando el contexto y las comprobaciones disponibles:
proponer de uno a tres pasos pertinentes basados en resultados comprobados,
sin iniciar otra tarea por el mero hecho de sugerirla. Proponer revisar los modelos y la configuración de Moodle; el siguiente paso posterior al cuestionario es añadir feedback con detalle por pregunta, manifiesto y hoja Moodle. Si ya están disponibles, ofrecer ese encargo sin regenerar modelos.

En cursos portables aplica la [convención de nombres](../../docs/PORTABLE.md) a las nuevas rutas descriptivas y consulta los espacios configurados. Conserva los originales y los nombres técnicos obligatorios. Para calificaciones sigue la [organización por modalidad](../../docs/ASSESSMENTS.md).
In portable courses use [portable names](../../docs/PORTABLE.md) for new descriptive paths, preserve originals and required technical names, and follow the [assessment layout](../../docs/ASSESSMENTS.md) for grades.

En cursos portables, si la actividad tiene número y título, usa `docencia.portable.activity_name(tipo, numero, titulo_breve)` para la carpeta nueva. Ejemplo: `practica-04-antenas`. Conserva las rutas existentes salvo migración aprobada.
For numbered activities with titles, use `activity_name(kind, number, short_title)` for new folders, e.g. `lab-04-antennas`. Preserve existing paths unless a migration is approved.


Si se consultó contenido del mapa, el agente principal aplica al cierre la [mejora continua](../../docs/MAPA-DOCENTE.md#mejora-continua) según la modalidad del curso. No repetirla al orientar, mantener el mapa o mostrar vistas.
