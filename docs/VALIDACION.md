# Coherencia del curso y ayuda visual de 0.23.0

Comprobaciones locales del 16 de diciembre de 2026 con un curso sintético.

- Las 544 pruebas de regresión pasaron con `RUN_PDF_TESTS=1`, incluidas las dos de PDF. Se probaron altas, cambios, traslados, ausencias, dependencias, protección de convocatorias y consultas sin escritura.
- En una carpeta local con 1.000 documentos breves, la mediana de cinco ejecuciones de `coherence-check` sin cambios fue de 85 ms, incluido el arranque de Python. La salida ocupó 79 caracteres. Tras modificar un archivo, la vista previa avisó del cambio sin leer el contenido de los documentos. La confirmación calculó una sola huella. Los tiempos dependen del equipo y del almacenamiento.
- Con `python tests/check_help_browser.py` se recorrieron los diez temas sin conexión en Chromium, en ambos idiomas, con cuatro anchos de pantalla y cinco opciones de campus. Se revisaron las capturas de escritorio y móvil y la impresión A4 de un recorrido de Canvas.
- Las equivalencias para otros campus son orientaciones. Estas comprobaciones no incluyen instalaciones en cuentas de profesores ni importaciones en LMS reales.

# Organización de materiales y catálogo

Comprobaciones locales del 24 de noviembre de 2026 en macOS con Python 3.12.9 y Chrome.

- Suite de regresión con las pruebas opcionales de PDF activadas. Incluye inicialización vacía, raíces personalizadas, instrucciones previas, adopción voluntaria, exclusión de entregas, clasificación jerárquica y prioridad de las confirmaciones.
- Cursos sintéticos con traslados manuales y aprobados, nombres cambiados, fuentes repetidas, desapariciones, colisiones, confirmación parcial, consolidación y cortes durante la operación o la reparación de enlaces. Se contrastaron UUID, versión, agrupación lógica, historial y conservación de los originales.
- Wiki con una fuente renombrada entre dos raíces, una fuente modificada, una promoción y un cambio de acceso. Se comprobaron el registro, los enlaces Markdown, el lector, las páginas dependientes y el bloqueo de la exportación estudiantil cuando cambian las autorizaciones.
- Lector y grafo probados en Chrome. Navegación, anclas, búsqueda, filtros, reorganización, vista móvil y funcionamiento sin red. Dos pruebas de renderizado PDF ejecutadas con el navegador local.
- Contraste de los contenidos funcionales de los dos paquetes, manifiestos y enlaces. Inicio desde una instalación extraída de solo lectura y desde otro directorio de trabajo.
- Las pruebas usan ficheros locales. La CI contempla Windows y Linux; esta comprobación se ejecutó en macOS. La instalación en los anfitriones, la importación real en Moodle y la publicación en GitHub son operaciones independientes.

# Categorías Moodle: validación local de 0.11.2

- 389 pruebas sin fallos; dos pruebas PDF opcionales omitidas.
- Verificada la correspondencia entre categoría GIFT, nombre visible y manifiesto,
  con conservación de pesos negativos y contenido ofuscado.
- Paquetes validados desde la fuente común. Importación real en Moodle e
  instalación en anfitriones no verificadas en esta entrega.

# Cuestionarios: comprobación local de 0.11.1

- Suite: 388 pruebas sin fallos, con dos pruebas PDF opcionales omitidas.
- PDF sintético generado con Chrome y revisado visualmente: cabecera, identificación,
  tipos de respuesta, círculos y cuadrados, y ausencia de avisos técnicos al alumnado.
- Pesos GIFT y correspondencias conservados; prueba de instrucciones mixtas correcta.
- Paquetes y validación pública comprobados. No se ha realizado importación real
  en Moodle ni una instalación nueva en los anfitriones.

# Recepción de actividades: comprobación local

Preparación local de 0.11.1: cambios en instrucciones, documentación, plantilla
y ejemplo. Las utilidades de cálculo y exportación no se han modificado.

- 50 pruebas correctas de calificaciones, recorrido conectado y empaquetado.
- Recorrido sintético completo ejecutado fuera del plugin: hojas de tarea y
  libro, feedback y originales conservados.
- Plantilla de recepción adaptada en una copia temporal: marcadores resueltos
  y enlaces a enunciado, rúbrica y guía comprobados.
- Revisados los escenarios de oferta sin aceptación, aceptación, carpeta ya
  preparada, entregas disponibles, hoja Excel y encargo conjunto de corrección
  y CSV. Son revisiones de instrucciones, no diálogos ejecutados en anfitriones.
- Validación pública y de enlaces, manifiestos sincronizados y paquetes desde
  fuente común. Instalación en anfitriones e importación real en Moodle pendientes.

# Validación local de 0.11.0

Comprobada el 21 de octubre de 2026 en macOS con Python 3.12. Estas
comprobaciones no acreditan instalación en ChatGPT Work o Claude Cowork ni
importación real en Moodle.

- Suite automatizada: **387 pruebas correctas**, incluidas las 2 pruebas PDF
  opcionales con Chrome instalado localmente.
- Pruebas de navegador del grafo, su reorganización y el lector de la wiki:
  correctas en Chrome, con filtros, enlaces, navegación, vista móvil y 600 nodos.
- Proyecto: `curso-v3` es el único formato de curso admitido. Configuración e
  inventario se sitúan en `_datos_internos_proyecto/`; una configuración en la
  raíz o una estructura desconocida producen diagnóstico. La inicialización
  repetida conserva instrucciones y no crea el mapa automáticamente.
- Reorganización: la herramienta prepara propuestas y detecta colisiones y
  solapamientos sin mover archivos. Los cuestionarios utilizados se conservan
  como conjuntos con manifiesto y bancos congelados.
- Cuestionarios: la selección reside en su propia carpeta; modelos, GIFT,
  manifiesto y snapshots mantienen correspondencias. La salida de curso usa
  `--layout curso-v3`; también existe la salida `flat` para uso independiente.
- Recorrido sintético ejecutado fuera de la instalación: tres modelos de seis
  preguntas, calificaciones y feedback generados; originales intactos.
- Validador del plugin, manifiestos y catálogo, y validador del mapa de ejemplo:
  correctos. El validador del mapa no comprueba encabezados ni anclas Markdown.
- ZIP de OpenAI, Claude y fuente preparados desde la misma fuente y validados
  por su contenido funcional. Los hashes están en `release/SHA256SUMS`.
- `git diff --check`: correcto.

La documentación conserva el [historial de versiones](../CHANGELOG.md) como
registro del desarrollo. El uso actual del plugin se describe únicamente para
proyectos `curso-v3`; el profesor puede incorporar materiales de años anteriores
como fuentes sin que eso implique leer configuraciones de versiones previas.
