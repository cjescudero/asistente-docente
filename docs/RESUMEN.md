# Resumen interactivo de calificaciones

«Abre el resumen de esta convocatoria sin recalificar. Quiero comparar los ejercicios y ver qué queda por validar».

El agente abre una vista local privada a partir de la valoración vigente. En **Revisión por indicador** puedes contrastar el lote completo y volver con **Resumen interactivo**. Los informes estáticos anteriores siguen funcionando por separado. El resumen no modifica notas, textos de feedback, archivos originales ni el campus.

En matrices con [evidencias vinculadas](../skills/actividades-evaluacion/references/evidencias.md), el detalle muestra el origen y la relación de cada cita. Si cambia un apartado, recarga para revisar los indicadores afectados.

## Cómo explorar el lote

- Pulsa el encabezado del examen, el total o una columna para ordenar. Los pendientes quedan al final. En pantallas estrechas desliza la tabla en horizontal.
- En **Comparar medias**, pulsa un ejercicio para abrir sus apartados y después un apartado para llegar a los indicadores. El selector **Analizar** cambia la columna de las estadísticas. Usa la flecha de retorno para subir de nivel.
- Pulsa una puntuación o un pendiente para consultar evidencias, motivos, propuesta y ajuste docente, si existe. Cierra el detalle para conservar el filtro y la ordenación. El asterisco identifica un ajuste. Una nota completa sigue siendo una propuesta hasta su validación expresa. La barra de avance se refiere al lote entero.
- Pulsa una barra del histograma para filtrar la tabla y los cálculos. Vuelve a pulsarla o usa **Quitar filtro**. El histograma conserva la distribución de referencia de esa columna. Los intervalos incluyen su extremo inferior y el último incluye el máximo.
- Cada columna tiene su propia muestra válida. Si falta un indicador, se excluyen las sumas que dependen de él. Las demás puntuaciones siguen disponibles. Un cero comprobado sí cuenta. La media, mediana, extremos y desviación típica poblacional incluyen las propuestas completas y los ajustes vigentes. La media relativa divide la media por el máximo. La proporción que alcanza al menos el 50 % es descriptiva y no decide quién aprueba.

## Preparación por el agente

1. Verificar actividad, convocatoria, rúbrica y versión de las decisiones. Para una consulta usar el lote ya valorado, sin abrir entregas ni iniciar una segunda corrección. Usar la [matriz privada de calibración](../skills/actividades-evaluacion/references/calibracion.md). Si procede de otro registro, preparar una vista de trabajo desidentificada con las decisiones existentes, sin inventar evidencia, jerarquía, referencias o conversiones. Una lista de notas globales no permite reconstruir el detalle. Avisar si falta la matriz.
2. Mantener el lote fuera del mapa, del LMS, del plugin y de carpetas públicas. Usar códigos neutros en los datos de trabajo. Revisar también el texto libre, las citas, la base y los títulos para retirar identificaciones. El visor asigna códigos E001, E002… según el orden de entrada. Las referencias estructuradas se traducen a esos códigos. No incluir identificadores en la prosa. Los códigos no garantizan anonimato ante evidencias reconocibles.
3. Abrir la utilidad con Python estándar. Las rutas del lote y del listado son privadas y externas al plugin. Entregar al profesor la URL temporal que imprime y mantener el servidor mientras se consulta. Para entrar directamente en la revisión, añadir `review` tras la barra final. Detener con Ctrl+C al terminar. Si la matriz cambia, comprobar la aprobación vigente, recargar y verificar la nueva valoración. Las peticiones con una revisión obsoleta se rechazan.

```sh
python scripts/resumen.py LOTE.json --language es
```

Por defecto solo se ven códigos. Únicamente a petición del profesor y con una correspondencia oficial explícita comprobada, pasar `--verified-roster LISTA.json`. El archivo independiente contiene `official` y `verified` verdaderos, el mismo `basis` del lote y `names` con un nombre por código de entrada. Verificar la fuente y el alcance antes de declarar esos campos. No inferir identidades por semejanza. Si hay dudas, abrir sin listado. El servidor comprueba las claves y el alcance declarado, pero no autentica por sí mismo el origen oficial. Los nombres se solicitan al pulsar el botón y se retiran al ocultarlos, cambiar de pestaña, imprimir o salir. No compartir la URL, el navegador ni capturas. No hay archivo exportado con nombres.

## Estructura y escalas

Se conservan los campos de [calibración](../examples/calibracion.json). El objeto opcional `approved` asocia cada código a un booleano. Solo el valor verdadero con todas las puntuaciones presentes significa validación docente. El ajuste `adjustment.score` prevalece sobre `score`. No duplicar el peso de un criterio distribuido entre varios apartados. Sin estructura explícita se muestran directamente los indicadores.

El campo opcional `exercises` contiene una lista de ejercicios con `label` y `sections`. Cada apartado incluye `label` e `indicators` con las claves exactas de sus indicadores. Cada indicador pertenece a un único apartado. En ejercicios y apartados, `max_score` permite especificar un máximo propio. Si falta, se usa la contribución máxima ponderada a la escala global. Cada grupo muestra su máximo multiplicado por la media ponderada de las fracciones obtenidas. Los indicadores conservan sus puntos nativos. El total se calcula directamente desde sus pesos, sin sumar escalas incompatibles ni redondear previamente. No usar con escalas no aditivas sin una equivalencia acordada.

Para practicar con un [ejemplo ficticio](../examples/resumen.py), elegir un archivo nuevo fuera del plugin y ejecutar desde la instalación:

```sh
python examples/resumen.py EJEMPLO.json
python scripts/resumen.py EJEMPLO.json
```

## English quick start

Ask “Show the grade overview for this batch without regrading.” Open **Review by indicator** to compare decisions. Select an exercise and a section to drill down, select a score to inspect evidence and adjustments, or click a histogram bar to filter. Missing scores affect only dependent totals. The 50% reference is descriptive. Use `--language en` for the English interface. Names require an explicitly verified official mapping and are hidden by default. Keep the local URL and all records private.
