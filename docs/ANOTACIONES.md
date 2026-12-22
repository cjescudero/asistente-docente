# Revisar la corrección sobre el escaneo

«Anota estos exámenes con la evaluación ya revisada. Conserva mis ajustes y enséñame las marcas antes de generar los PDF».

El [visor de evaluación](../skills/actividades-evaluacion/SKILL.md) abre una copia privada. Elige un criterio para saltar a su página, alterna **Original** y **Con marcas**, amplía la zona y pulsa el subrayado o su número en el margen. El comentario ampliado explica la decisión. Puedes editar y guardar la nota breve sin cambiar la calificación, el estado de aprobación, la justificación ni los comentarios del campus. En móvil, desplázate hasta el detalle de la marca. Cierra el servidor al terminar.

El PDF contiene las páginas seleccionadas y las observaciones breves. **El propio manuscrito puede identificar a su autor.** Revisa imágenes, márgenes y destinatarios antes de cualquier uso. Mantén todo el lote fuera del mapa, del alumnado y de carpetas públicas. No enviar al LMS.

Al trabajar con [transcripciones vinculadas](../skills/actividades-evaluacion/references/evidencias.md), comprobar también las citas de otros ejercicios antes de reutilizar las marcas.

## Procedimiento para el agente

1. Trabajar por código y convocatoria en la carpeta privada de corrección. Identificar con certeza el examen y la versión de su [transcripción cerrada](MANUSCRITOS.md). Si hay dudas de lectura, resolverlas por separado. Terminar la valoración por rúbrica y la [calibración transversal](../skills/actividades-evaluacion/references/calibracion.md) cuando proceda. Para anotar una evaluación existente, usar exclusivamente sus decisiones vigentes. No recalificar ni regenerar el CSV.
2. Leer el ejercicio completo con sus continuaciones, fórmulas, dibujos y posibles respuestas en otros apartados. Excluir portadas y páginas de identificación. Preparar copias orientadas de las páginas pertinentes en PNG o JPEG. Si se parte de PDF, rasterizar localmente sin alterar el original, manteniendo su numeración. Verificar identidad y correspondencia visual de cada página. Evitar metadatos personales.
3. Por indicador, elegir la evidencia principal, anotar página, pasaje y coordenadas relativas a la imagen ya orientada. Citar las evidencias adicionales en el localizador y en el detalle. Distinguir competencias diferentes en el mismo pasaje sin duplicar puntuación ni descuentos. Dejar espacio bajo la evidencia para el subrayado y a su lado para el número. Una omisión se señala solo en el margen. Agrupar el cero de un ejercicio entero solo si el blanco se verificó en todas sus páginas y la rúbrica lo permite. Una lectura dudosa no es un blanco.
4. Respetar las [lecturas admitidas](../skills/actividades-evaluacion/references/interpretaciones.md) en la valoración vigente. No marcar como error una alternativa aceptada. Redactar notas breves concretas acordes con la valoración efectiva y un comentario ampliado por marca. Excluir identidad personal, comparaciones, ajustes internos, comentarios de otros y justificaciones reservadas. Usar códigos cortos de rúbrica. No copiar los textos privados de la matriz. Comprobar signos, puntos y subtotales con el registro.
5. Previsualizar cada página y cotejarla con el original. Si un signo toca texto o se cruzan dos marcas, ajustar las cajas y repetir. Confirmar las posiciones solo tras comprobarlas. La confirmación técnica no aprueba la calificación. Si cambian las fuentes, notas de partida, rúbrica, evidencia o nivel, actualizar la copia de trabajo, revisar y reescribir los textos afectados antes de confirmar de nuevo. Los cambios fuera de la carpeta de trabajo requieren comprobar versiones y renovar las copias. Un PDF previo es una instantánea y no se actualiza solo.
6. Abrir la revisión docente. Tras las ediciones, exportar un PDF nuevo por examen, contrastar cada página renderizada, el orden, la legibilidad y el estado. Si una página es densa, se repite la imagen con las siguientes marcas numeradas. No sumar de nuevo su subtotal. Señalar incidencias y retirar de uso cualquier copia obsoleta. No sustituir originales.

## Archivos de trabajo

El agente prepara estos archivos en una carpeta por examen, fuera de la instalación. El profesor no necesita editar JSON. Véase el [ejemplo ejecutable](../examples/anotaciones/demo.py).

- `transcription.json` es la exportación cerrada con sus números de página. Deben coincidir en orden con los escaneos seleccionados.
- `evaluation.json` usa los campos numéricos de la [matriz](../examples/calibracion.json). Extraer solo el código necesario en `codes` y sus filas en `indicators`. Conservar `grade_max`, `weight` porcentual, `max_score`, niveles y `adjustment.score` vigente, que prevalece sobre `score`. Añadir `approved` por código únicamente según la decisión efectiva. Cualquier pendiente deja el total abierto. Un ajuste posterior exige comprobar de nuevo la aprobación. No deducirla de los puntos. Si se parte de otro formato, trasladar literalmente las decisiones verificadas. Para escalas no aditivas o sin equivalencia numérica acordada, detener el cálculo y consultar al profesor.
- `annotations.json` contiene `language` (es/en), `code`, `sources` con los nombres locales de la rúbrica y demás fuentes de control, `pages` con número real y archivo y `exercises` con identificador breve, páginas completas y marcas. Usar archivos locales sin enlaces simbólicos, nombres de imagen ASCII con letras, dígitos, guiones o guiones bajos y extensión png, jpg o jpeg.
- Cada marca vincula `criteria`, `page`, `locator`, `note` (hasta 80 caracteres en una línea) y `comment`. En modo `passage`, `box` es [izquierda, arriba, ancho, alto] en proporciones de 0 a 1 desde la esquina superior izquierda. Puede estar en otra página del examen. Usar `omission` con fila valorada, `pending` sin puntos o `blank` sin caja. Solo `blank` admite varios criterios, todos a cero, con `blank_verified` verdadero en el ejercicio. Cada indicador puntúa una vez. Los puntos de cada marca usan su máximo original. Los subtotales de ejercicio y el total usan la escala ponderada global sin redondeo prematuro.
- `annotation-notes.sqlite3` guarda la revisión local y las ediciones del margen. Las modificaciones de los archivos vinculados invalidan la confirmación y las ediciones anteriores dejan de aplicarse. Reabrir el visor tras cambios externos. La herramienta verifica las huellas y las coordenadas numéricas. La pertinencia y la ubicación visual requieren inspección.

## Ejecución local

Desde la raíz del plugin, sustituir CARPETA por una ruta privada. El primer comando solo crea un ejemplo ficticio en un destino nuevo. Para un lote, repetir la revisión por examen con sus datos propios. El visor usa Python estándar y una URL temporal en el equipo local. Detenerlo con Ctrl+C. El PDF requiere [Playwright y Chromium](INSTALACION.md). El tipo manuscrito depende de las fuentes disponibles. No se descargan fuentes ni se envían imágenes.

```sh
python examples/anotaciones/demo.py CARPETA --dense
python scripts/anotaciones.py preview CARPETA
python scripts/anotaciones.py confirm CARPETA HUELLA_REVISADA
python scripts/anotaciones.py serve CARPETA
python scripts/anotaciones.py pdf CARPETA DESTINO_NUEVO.pdf
```

## English quick start

Ask “Annotate the scans using my existing grades without regrading.” After transcription is closed and grading complete, review the private overlay. Select an indicator, zoom and compare the scan with its marks. Click a mark to read the explanation. Editing a short note leaves grades, approval and LMS feedback unchanged. Recheck positions and notes after any source or decision changes. Export one private PDF per exam. Handwriting and the scan itself may reveal personal data. Never upload automatically.
