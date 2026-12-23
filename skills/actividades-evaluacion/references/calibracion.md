# Calibración transversal antes de la revisión individual

Antes de comparar, revisar y registrar las [interpretaciones admisibles](interpretaciones.md) del enunciado para cada indicador. La frecuencia de una respuesta no determina su validez. Aplicar al corregir un lote. Para una sola entrega, conservar la misma exigencia y documentar la evidencia sin inventar comparaciones. Una edición de comentarios conserva las notas.

## Leer una vez y comparar por indicador

1. Identificar convocatoria, enunciado, rúbrica aplicable, versiones de las fuentes y códigos de entrega. Separar grupos con distintas exigencias. Dos variantes son comparables solo para indicadores que exijan desempeños equivalentes en condiciones equivalentes. Registrar ausentes aparte. No utilizar notas previas.
2. Registrar las [evidencias propias y complementarias](evidencias.md) y comprobar su vigencia. Leer cada ejercicio completo, incluidos apartados, márgenes, continuaciones, ecuaciones, tablas, dibujos y anexos. Partir de la transcripción cerrada si el examen es manuscrito. Resolver las dudas de lectura en la revisión de manuscritos. Cuando lo exija el indicador, cotejar la entrega original del mismo código y citar ambos localizadores. La entrega no suple lo omitido en la prueba.
3. Construir una matriz privada de códigos por indicadores. Reutilizar la lectura mediante referencias a los fragmentos. Una respuesta sin encabezado puede aparecer en otro apartado. Relacionarla con cada competencia distinta que demuestre, explicando qué acredita en cada una. No premiar el mismo mérito ni descontar el mismo defecto dos veces. Si se reparte la lectura, reunir todas las filas antes de decidir los umbrales.
4. Distinguir blanco **comprobado en todo el ejercicio** (cero si corresponde), respuesta incorrecta o incompleta, evidencia distribuida y evidencia imprescindible inaccesible o ilegible. En este último caso indicar qué falta y cómo resolverlo, sin puntuar ese indicador. Resolver los demás. Un encabezado ausente o un fallo de extracción nunca demuestra un blanco.
5. [Normalizar la exigencia](#normalización-de-la-exigencia) por indicador. Antes de decidir, leer juntas todas las respuestas comparables, incluidas las que siguen otro método. Con menos de dos respuestas valorables, aplicar directamente la rúbrica y explicar el resultado individual.
6. Reaplicar el umbral a **todo** el grupo, incluidos los primeros casos y los que resolvió otro agente. Justificar diferencias entre casos próximos. Recalcular propuestas con los niveles, pesos y escala vigentes sin redondear hasta la salida acordada. No reescalar pendientes. Revisar cada comentario desde la respuesta propia. Si cambia un original, una transcripción, la rúbrica o el grupo comparable, avisar antes de reutilizar resultados, identificar los indicadores afectados y recalibrarlos para todo el grupo. Verificar de nuevo las referencias y las propuestas dependientes.
7. Presentar primero el informe transversal, luego la revisión individual. Registrar aparte cada ajuste expreso del profesor y el motivo. Si cambia el umbral general, revisar también los casos equivalentes. Sincronizar la valoración revisada y el feedback individual antes de preparar cualquier exportación solicitada. No aprobar ni enviar al LMS. Nunca incluir códigos ajenos, posiciones, referencias comparativas ni umbrales derivados del lote en los comentarios individuales.

En exámenes presenciales y defensas, terminar con la [revisión comprensiva](interpretaciones.md#revisión-comprensiva). Si una nueva lectura modifica el umbral, repetir la comparación del indicador antes de presentar el informe.

## Normalización de la exigencia

- **Definir lo esencial.** Partir del enunciado y de los requisitos obligatorios de la rúbrica. Distinguirlos de detalles de presentación y de pasos propios de la solución de ejemplo. Comparar lo que demuestra cada respuesta completa, sin combinar aciertos de personas distintas para construir una respuesta ideal.
- **Elegir referencias.** Localizar y citar por código las respuestas que mejor satisfacen el criterio, aunque sean concisas o distintas entre sí. Si una lectura defendible acredita lo esencial y solo faltan detalles menores, conceder el máximo a esa respuesta y a todas las equivalentes. Documentar qué evidencia basta para cada vía válida. Un empate numérico por sí solo no demuestra equivalencia.
- **Revisar cada criterio sin máximo.** Volver al mejor caso y preguntar qué requisito concreto impide darle todos los puntos. Si el descuento depende de una preferencia del corrector, retirarlo y revisar al resto. Si persiste una carencia sustantiva, citarla en el motivo del criterio y aplicar el nivel previsto. Distinguir la mejor respuesta disponible de un ejemplo plenamente correcto. Si falta evidencia decisiva, indicar qué queda pendiente. No imponer máximos, curvas, cuotas ni una distribución.
- **Separar decisiones.** Registrar las excepciones expresas del profesor por separado y con su alcance. No introducir escalones ni extenderlos a otros criterios por analogía. Si la decisión redefine el umbral común, comprobar todos los casos equivalentes. Mantener las comparaciones exclusivamente en el informe privado.

**Ejemplo ficticio.** Si se pide justificar una pendiente, dos respuestas pueden merecer el máximo con un gráfico a escala o una expresión algebraica. Si todas dan el resultado y ninguna aporta la justificación exigida, conservar el nivel inferior y explicar la omisión. Si falta la página del gráfico, dejar el caso pendiente hasta comprobarla.

**Consistent grading.** For each comparable criterion, check the strongest actual responses against the essential requirements. Give full credit to every defensible equivalent. If none qualifies, explain the substantive gap. Separate unresolved evidence and teacher exceptions. Never rescale grades to force a maximum.

## Consulta posterior

Conservar la jerarquía real y las aprobaciones expresas de la valoración vigente. Ofrecer al profesor el [resumen interactivo](../../../docs/RESUMEN.md). La revisión local por indicador y el resumen se enlazan en ambos sentidos. La consulta no repite la calibración ni altera el informe estático.

## Informe reservado

Guardar en el espacio de corrección fuera del mapa, separado del CSV. Incluir resumen de propuestas, ajustes y pendientes motivados, seguido de una sección por indicador con requisito, umbral, códigos de referencia, evidencia, justificación y **todas** las respuestas con sus localizadores. Conservar fórmulas y referencias a figuras en la fuente privada. Para textos largos, enlazar el ejercicio íntegro desde la ficha privada y reproducir los fragmentos relevantes. Para una escala cualitativa o reglas no aditivas, usar esta misma estructura en Markdown respetando los niveles sin convertirlos a puntos.

Para rúbricas numéricas aditivas, el agente puede preparar un JSON privado como el [ejemplo ficticio](../../../examples/calibracion.json) y ejecutar desde el plugin, con rutas de trabajo externas:

```sh
python scripts/calibracion.py LOTE.json INFORME.html --language es
```

Usar `en` y redactar los campos explicativos en inglés cuando proceda. El [generador](../../../scripts/calibracion.py) valida y suma decisiones ya justificadas. No lee entregas, decide méritos ni genera archivos de importación.

- `basis` identifica grupo y versiones comprobadas. `codes` contiene códigos únicos. `grade_max` fija el máximo de la escala desde cero. Generar un informe por grupo comparable, sin sumar subtotales de grupos distintos.
- En `indicators`, conservar máximos, pesos porcentuales que sumen 100 y, si son discretos, puntos permitidos en `levels`. Usar fracciones como "1/3" para valores exactos. `threshold` y `rationale` explican umbral y decisión. En `references` incluir los códigos elegidos entre las mejores respuestas antes de ajustes, o una lista vacía si no hay comparación.
- Cada fila incluye evidencia localizada y motivo. Usar `evidence` con respuesta y puntos, `blank` con comprobación y puntuación según rúbrica, o `pending` sin puntos. Cuando `check_original` esté activo, documentar `original` para cada decisión puntuada. Si la rúbrica exime un blanco confirmado de cotejo, justificar esa excepción en el campo. `adjustment` es opcional, solo por decisión docente y con motivo.
- El informe agrupa los criterios según las propuestas previas a los ajustes docentes. Separa los casos con máximo, sin máximo, pendientes de completar y con menos de dos respuestas valorables. Muestra los códigos que alcanzan el máximo o empatan en el mejor nivel. El agente debe justificar la equivalencia y cualquier carencia sustantiva en `rationale`. Los blancos comprobados cuentan en la nota según rúbrica, pero no sirven como referencia.
- El resumen conserva fracciones exactas y muestra subtotales si falta evidencia. Verificar manualmente el significado y la equivalencia de las respuestas. El HTML no sustituye al registro de evaluación individual ni se entrega al alumnado.
