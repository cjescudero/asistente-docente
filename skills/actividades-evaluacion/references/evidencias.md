# Evidencias complementarias y vigencia de la valoración

## Qué comprobar antes de descontar

1. Confirmar persona por código verificado, actividad, convocatoria, fase y condiciones de la pregunta. Usar solo transcripciones cerradas. Para una sola entrega, aplicar la misma revisión que para cada integrante del lote. No buscar entre respuestas de otros estudiantes.
2. Leer el ejercicio completo con apartados y continuaciones. Si parece faltar una evidencia, buscar en ejercicios o fases **relacionados de esa misma actividad**. Usar los localizadores ya disponibles y abrir solo los pasajes pertinentes, incluidas fórmulas, unidades, esquemas, dibujos y tablas. Cotejar el original cuando proceda. No usar la coincidencia temática como prueba.
3. Identificar qué concepto exige el indicador de destino, qué fragmento exacto lo acredita y por qué permite trasladar esa evidencia. Registrar también la fuente propia. Si una fórmula en el segundo ejercicio demuestra una conversión necesaria en el primero, reconocer allí la conversión. Puntuar en el segundo solo la competencia distinta que corresponda. No duplicar el mérito ni descontar dos veces un mismo error.
4. Si el enunciado exige justificar en un lugar concreto o en una fase determinada, respetar esa condición. No completar lagunas con intenciones supuestas, usar actividades independientes ni confundir una evidencia ya disponible con una subsanación posterior. Separar fases y aplicar las [excepciones expresas](interpretaciones.md) solo en su ámbito. No fijar porcentajes adicionales. Si falta una fuente imprescindible, mantener la decisión pendiente sin asignar cero.
5. Mostrar las citas y su relación con el criterio en la revisión privada. Revisar las lecturas admisibles y después calibrar cuando haya lote comparable. El feedback explica la evidencia propia sin códigos ajenos, rutas, versiones, comparaciones ni decisiones privadas.

## Registro por apartado

En una corrección nueva con transcripciones, usar la [matriz de calibración](calibracion.md) y el [ejemplo ejecutable](../../../examples/evidencias.py). Guardar el trabajo en la raíz privada de la corrección. La matriz y los originales pueden estar en esa raíz y sus subcarpetas. Usar rutas relativas descendentes con barras normales, sin enlaces ni rutas personales. La matriz puede tener un único código y referencias de comparación vacías.

- La matriz identifica `activity_id` y `attempt_id`. Su objeto `transcripts` asocia cada clave de fuente con `path`, `code`, esos dos identificadores, `phase` y `verified: true`. Comprobar el emparejamiento con la correspondencia oficial antes de declararlo. No deducirlo de nombres parecidos. Si la transcripción contiene estos identificadores deben coincidir. La exportación cerrada habitual no incluye identidades. En ese caso la correspondencia depende del registro verificado por el docente.
- Cada fila incluye `links` con al menos una evidencia `own` y las `related` que realmente sustentan la decisión. Cada enlace declara `kind`, `source`, `section`, número real `page`, posiciones `parts` en la lista de bloques de esa página (desde 1), cita literal `quote`, concepto `concept` y justificación `relation`. Indicar todos los bloques necesarios. Usar varios enlaces si hay continuaciones. Citar el nombre neutro del dibujo y describir el trazo en la relación. Para un bloque propio comprobado vacío usar `[blank]`. No inventar un bloque si falta la página. Resolver primero la ausencia.
- La herramienta verifica las citas contra los bloques y calcula una huella SHA-256 por enlace, incluidos los dibujos referenciados. El conjunto de enlaces también queda vinculado al criterio. La selección de los pasajes, el significado y la relación pedagógica corresponden al agente y al profesor. Revisar los textos libres para evitar identificaciones.
- El agente ejecuta estos comandos desde el plugin con rutas externas. La primera línea solo prepara la demostración ficticia en una carpeta nueva. Las salidas se crean junto al borrador, sin sobrescribirlo.

```sh
python examples/evidencias.py LOTE
python scripts/evidencias.py bind LOTE/draft.json LOTE/matrix.json
python scripts/evidencias.py check LOTE/matrix.json
python scripts/resumen.py LOTE/matrix.json
```

## Qué ocurre si cambia una fuente

Al abrir el informe, consultar el resumen o comprobar la matriz, se vuelve a leer la fuente real de cada enlace. En las vistas locales vinculadas se comprueba también al recuperar el foco y periódicamente mientras están visibles. No hay un servicio en segundo plano. La comprobación manual devuelve 0 si los enlaces siguen vigentes, 1 si hay códigos e indicadores por revalidar y 2 ante un error de entrada. Es una comprobación de dependencias, no una aprobación académica.

Una cita propia o complementaria modificada, desaparecida, ilegible o reabierta deja pendiente el indicador dependiente. La vista retira propuesta, ajuste efectivo, explicación anterior, total y aprobación afectados. Suspende la comparación de ese indicador hasta revisar sus referencias. No recalifica ni propaga la incidencia a criterios afines sin enlace. Los demás resultados válidos siguen visibles. El registro privado original conserva las decisiones como antecedentes para revalidar. Una fuente restaurada exactamente recupera su huella. Los índices de bloque son posicionales, por lo que un desplazamiento exige comprobar de nuevo el localizador.

Avisar al profesor de los cambios y de cualquier demora prevista. Revisar el nuevo texto, los cruces y el alcance de cada decisión. No renovar huellas automáticamente. Solo después de comprobar el caso y consultar los ajustes y aprobaciones afectados, preparar un borrador actualizado que retire `version` de los enlaces revisados y `link_set` de sus filas. Dejar pendientes las decisiones sin resolver. Regenerar las referencias comparativas, comentarios y marcas que corresponda, comprobar la nueva matriz y sustituir los derivados obsoletos según el procedimiento vigente.

## Anotaciones y exportación

- Para la [copia anotada](../../../docs/ANOTACIONES.md) usar la matriz vinculada en `evaluation.json`, con las fuentes de la persona en su árbol privado. Si se extrae una ficha individual conservar sus enlaces a los originales vigentes. No sustituir las fuentes por copias desconectadas. Una dependencia inválida bloquea la revisión anotada y el PDF de ese examen hasta su revalidación.
- Para [calificaciones](../../../docs/CALIFICACIONES.md) individuales vinculadas añadir al borrador de exportación `"evidence_matrix": {"path":"matrix.json","verified":true,"codes":{"001":"B"}}`. Las claves de `codes` son identificadores exactos de exportación y sus valores son códigos privados inequívocos. Usar los mismos identificadores de criterio, escala, máximos, pesos, actividad y convocatoria. No vincular un grupo como si fuera una persona. Verificar los comentarios vigentes antes de ejecutar `python scripts/evidencias.py bind-export LOTE/borrador.json LOTE/exportacion.json`. Usar esa salida en el procedimiento habitual. El vínculo y las citas no se añaden al CSV.
- Si falta evidencia, cambia la decisión o el comentario vinculado, se bloquea la exportación solicitada. Para avanzar con los demás, preparar una salida revisada solo con los casos vigentes y mantener los pendientes sin calificar. No importar automáticamente. Los archivos ya descargados, impresos o enviados al campus no se pueden revocar desde el plugin. Identificarlos como obsoletos y retirarlos de uso antes de regenerar.
- Las matrices antiguas sin enlaces y las evaluaciones sin transcripción conservan su funcionamiento. No afirmar que sus fuentes se han verificado automáticamente. Para incorporar el control a una valoración anterior se necesita cotejar y vincular primero las fuentes reales.
