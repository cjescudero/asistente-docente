# Guía visual de los procesos docentes

Elige una tarea concreta. Los diagramas indican qué aportas, qué prepara el
asistente y en qué momento te toca decidir. Puedes leerlos aquí o
[descargar la guía visual interactiva](https://github.com/cjescudero/asistente-docente/releases/latest/download/ayuda-visual.html)
y abrirla en tu navegador sin conexión. Si ya tienes la carpeta del plugin,
abre el [archivo local](ayuda-visual.html). La guía solo explica el proceso.

El profesor opera el campus con [ayuda para Moodle](MOODLE.md#acompañamiento-en-moodle)
o con [equivalencias para otros LMS](OTROS-LMS.md).

## Elige tu recorrido

```mermaid
flowchart TD
    A{"¿Con qué quieres empezar?"} -->|Una carpeta de materiales| B["Acordar fuentes y preparar un mapa"]
    A -->|Un objetivo de aprendizaje| C["Diseñar una actividad y su rúbrica"]
    A -->|Unas preguntas| D["Revisar el banco y elegir modelos"]
    B --> E["Consultar, explicar o actualizar un tema"]
    C --> F["Contrastar entregas con los criterios distribuidos"]
    D --> G["Ensayar la recogida de respuestas en el campus"]
    F --> H["Revisar notas y comentarios privados"]
    G --> H
```

El mapa facilita reutilizar conocimiento, pero una tarea con adjuntos suficientes
puede hacerse sin él. En cualquier punto: **«¿Qué puedo hacer ahora?»** activa la
ayuda contextual. Puedes pedir español simplificado o inglés técnico claro junto con cualquiera de estos encargos.

## 1. Inicializar o adaptar el proyecto

**Petición:** «Prepara esta carpeta para mi asignatura y revisa cómo organizar lo que contiene».

```mermaid
flowchart TD
    A[Profesor indica carpeta y propósito] --> B[Agente lee instrucciones e inventaría materiales]
    B --> C{¿Hay materiales?}
    C -->|No| V[Explicar cómo añadir adjuntos, ZIP o archivos más adelante]
    C -->|Sí| O{¿Cómo guardar los originales?}
    O -->|1. Organizar por contenido| D[Proponer destinos dentro de Material docente]
    O -->|2. Mover sin reorganizar| T[Conservar nombres y árbol en Material docente]
    O -->|3. Mantener ubicación| G[Reutilizar rutas y advertir de posibles confusiones]
    T --> E{¿Aprueba los orígenes y destinos?}
    D --> E
    E -->|Todo o parte| F[Verificar colisiones y mover solo lo aprobado]
    E -->|Revisar| O
    V --> I[Preparar espacios e instrucciones]
    F --> I
    G --> I
    I --> J[Acordar fuentes y ofrecer el mapa cuando haya materiales]
```

**Resultado.** El curso conserva los originales según la opción elegida y separa los productos de IA, la gestión y las evaluaciones privadas. La creación del mapa requiere un encargo.
[Skill de inicialización y adaptación](../skills/proyecto-docente-inicializacion-adaptacion/SKILL.md) ·
[Organización del proyecto](PROYECTO-DOCENTE.md).

## 2. Crear y consultar el mapa docente

**Petición:** «Crea el mapa con estas fuentes; explica los conceptos y enlaza sus referencias».

```mermaid
flowchart TD
    A[Fuentes elegidas y exclusiones] --> B[Inventariar y leer el contenido accesible]
    B --> C[Redactar explicaciones, relaciones y referencias]
    C --> D{¿Afirmaciones trazables?}
    D -->|No| E[Registrar dudas y revisar las fuentes]
    E --> C
    D -->|Sí| F[Profesor revisa una muestra]
    F --> G[Wiki Markdown, lector HTML y grafo]
    G --> H[Consultar desde el índice y seguir enlaces]
    H --> I[Volver al original para ampliar o verificar]
    J[Cambian las fuentes] --> K[Revisar las páginas dependientes]
    K --> C
```

**Resultado:** `mapa-docente/` contiene una síntesis explicativa, no solo un índice.
Las entregas y notas quedan fuera del corpus; las vistas estudiantiles excluyen
contenido reservado. Regenerar las vistas no exige reescribir la wiki.
[Crear y visualizar](../skills/mapa-docente-creacion-visualizacion/SKILL.md) ·
[Consultar](../skills/mapa-docente-consulta/SKILL.md).

## 3. Diseñar una actividad mediante diálogo

**Petición:** «Diseñemos una actividad sobre estos materiales; acuerda conmigo evidencias y entregables».

```mermaid
flowchart TD
    A[Materiales, objetivos, nivel y ejemplos anteriores] --> B[Profesor y agente acuerdan duración, recursos y uso de IA]
    B --> C[Proponer tareas, hitos y evidencias]
    C --> D[Definir criterios y rúbrica]
    D --> E{¿Objetivos, tareas y criterios están alineados?}
    E -->|No| C
    E -->|Sí, revisión docente| F[Preparar archivos de la actividad]
    F --> G[Alumnado: enunciado, plantillas y criterios generales]
    F --> H[Docente: rúbrica completa y guía de corrección]
    F --> I[Ofrecer preparar la recepción de entregas]
```

**Resultado:** conjunto en `Material generado por IA/actividades/<actividad>/`.
Se diseña teniendo en cuenta el acceso a IA, sin exigir su uso por defecto:
justificaciones, contrastes y decisiones permiten observar comprensión.
[Preparar actividades](../skills/actividades-preparacion/SKILL.md) · [Guía](ACTIVIDADES.md).

## 4. Recibir y evaluar entregas

**Petición:** «Evalúa estas entregas con el enunciado y la rúbrica y prepara la hoja Moodle con notas y comentarios».

```mermaid
flowchart TD
    A[Profesor descarga entregas y hoja CSV de Moodle] --> B[Guardar originales en recibidos]
    C[Enunciado, rúbrica y solución disponible] --> D[Identificar trabajos y valorar evidencias por criterio]
    B --> D
    D --> E{¿Identificación y datos obligatorios válidos?}
    E -->|No| F[Registrar incidencias y resolverlas sin asignar ceros automáticos]
    F --> D
    E -->|Sí| G[Propuesta de nota y feedback individual]
    G --> H{Revisión del profesor}
    H -->|Corregir| D
    H -->|Aprobar| I[Copia del CSV con notas y comentarios; auditoría]
    I --> J[Profesor importa y comprueba en Moodle]
```

**Dónde poner los archivos:**

```text
Entregas/<actividad>/<convocatoria>/
├── LEEME.md
├── recibidos/
│   ├── entregas/
│   └── hoja-original-moodle.csv
└── correccion/
    └── Informes, incidencias y copia del CSV para importar
```

El ejemplo anterior corresponde a la hoja sin conexión. Para el libro, el Excel aporta solo las cabeceras y el listado oficial identifica al alumnado. En `Correcciones/` se guarda el CSV del curso y una carpeta de resultados por actividad.
No asociar personas por semejanza de nombres. La valoración cualitativa puede
avanzar mientras se resuelven incidencias; la exportación ambigua se bloquea.
[Evaluar actividades](../skills/actividades-evaluacion/SKILL.md) · [Calificaciones](CALIFICACIONES.md).

## 5. Crear bancos asociados a materiales

**Petición:** «Propón un banco para estos temas, con cobertura y variantes justificadas».

```mermaid
flowchart TD
    A[Fuentes y objetivos; ejemplos históricos si existen] --> B[Acordar cobertura, dificultad y cantidad de principales]
    B --> C[Redactar preguntas, variantes, claves y explicaciones]
    C --> D[Vincular cada pregunta con materiales y conceptos]
    D --> E{¿Formato válido y contenido revisado?}
    E -->|No| C
    E -->|Sí| F[GIFT, metadatos y registro en el catálogo]
    F --> G[Disponibles para combinar en cuestionarios]
```

**Resultado:** `Material generado por IA/bancos/<banco>/`, con archivos individuales,
sin ZIP por defecto. `01-A`, `01-B`… son variantes de una principal. Se parte de
cuatro modelos y se proponen hasta cuatro variantes pertinentes por principal;
el profesor ajusta la cantidad. Validar sintaxis no demuestra calidad pedagógica.
[Crear bancos](../skills/cuestionarios-bancos-preguntas-creacion/SKILL.md) · [Catálogo](BANCOS.md).

## 6. Componer los modelos para imprimir y evaluar

**Petición:** «Prepara modelos que cubran estos temas; propón cantidad de preguntas y duración».

```mermaid
flowchart TD
    A[Bancos revisados y objetivos del cuestionario] --> B[Acordar cuotas, preguntas, modelos, duración y puntuación]
    B --> C{¿Hay preguntas suficientes?}
    C -->|No| D[Profesor ajusta cuotas o encarga ampliar bancos]
    D --> B
    C -->|Sí| E[Seleccionar reproduciblemente y variar entre modelos]
    E --> F[Congelar bancos y correspondencias en el manifiesto]
    F --> G[PDF del alumnado]
    F --> H[Solucionarios docentes]
    F --> I[GIFT ofuscados con categorías por modelo]
    G --> J[Revisar orden, opciones, pesos y legibilidad]
    H --> J
    I --> J
```

**Resultado:** `Material generado por IA/cuestionarios/<cuestionario>/`, con
`alumnado/`, `docente/` y `_datos_internos/`. Ningún modelo repite una principal;
se busca diversidad sin prometer un óptimo. Emparejamiento queda fuera del
circuito impreso. El GIFT contiene claves y permanece reservado al docente.
[Crear modelos](../skills/cuestionarios-modelos-imprimir-evaluar/SKILL.md) ·
[Puntuaciones y límites](PUNTUACION-CUESTIONARIOS.md).

## 7. Preparar Moodle: trabajo del profesor

Si el campus es otro, salta a [la prueba con dos preguntas](OTROS-LMS.md#recoger-respuestas-de-un-modelo-impreso).

```mermaid
flowchart TD
    A[GIFT ofuscados y manifiesto] --> B[Importar preguntas por categorías de modelo]
    B --> C[Crear un cuestionario Moodle para cada modelo]
    C --> D[Ordenar por referencia y verificar cada posición del papel]
    D --> E[Desactivar mezclas de preguntas y respuestas]
    E --> F[Comprobar puntuación y opciones de revisión]
    F --> G{¿Vista de estudiante coherente con el papel?}
    G -->|No| D
    G -->|Sí| H[El profesor habilita el cuestionario]
```

Categoría de ejemplo:
`RespuestasCuestionariosOffline/Talleres 5-8/Modelo 01`.
Importar GIFT no crea la actividad cuestionario ni garantiza su orden.
Los pesos negativos se conservan, pero hay que comprobar el comportamiento
real de la puntuación. [Preparación de Moodle](MOODLE.md).

## 8. Del papel a la nota: recorrido del alumnado

```mermaid
flowchart TD
    A[Recibir el modelo en papel] --> B[Resolver durante el tiempo acordado]
    B --> C[Abrir en Moodle el cuestionario del mismo modelo]
    C --> D[Transcribir opciones o valores por número de pregunta]
    D --> E[Comprobar modelo, numeración y respuestas]
    E --> F[Enviar respuestas]
    F --> G[Moodle aplica las claves y reglas configuradas]
```

Moodle muestra «Pregunta 01» y «Respuesta A», etc., sin el enunciado original.
La ofuscación reduce lo expuesto en pantalla; no elimina la consulta por otros
canales. El profesor debe prever tiempo de transcripción y accesibilidad.

## 9. De las calificaciones a las observaciones útiles

**Petición:** «Añade observaciones de mejora con este detalle de respuestas, el manifiesto y la hoja de calificaciones; conserva las notas».

```mermaid
flowchart TD
    A[Detalle por pregunta y calificaciones exportados de Moodle] --> C[Cruzar persona, modelo, número y respuesta]
    B[Manifiesto, banco congelado y metadatos] --> C
    C --> D{¿Datos obligatorios completos y sin ambigüedades?}
    D -->|No| E[Registrar incidencias; bloquear exportación hasta resolver]
    E --> C
    D -->|Sí| F[Priorizar hasta tres dificultades y recomendar repaso]
    F --> G[Profesor revisa comentarios y referencias]
    G --> J{¿Aprueba el profesor?}
    J -->|Ajustar| F
    J -->|Sí| H[CSV por modelo con notas e identificadores conservados]
    H --> K[El profesor verifica la vista previa]
    K -->|Correcta| I[El profesor importa los comentarios y contrasta las notas originales]
    K -->|Hay diferencias| E
```

Una nota global no permite inferir dificultades conceptuales. No se reconstruye
la pregunta desde un banco modificado ni se deduce con certeza el razonamiento
del estudiante por una opción. Las recomendaciones enlazan material accesible al
alumnado y los no presentados quedan sin comentario.
[Observaciones sobre calificaciones](../skills/cuestionarios-observaciones-calificaciones-alumnado/SKILL.md).

## 10. Apuntes y apoyos visuales

```mermaid
flowchart TD
    A[Fuentes, objetivo y audiencia] --> B{¿Qué material hace falta?}
    B -->|Explicación para estudiar| C[Preparar apuntes con ejemplos y referencias]
    B -->|Síntesis visual| D[Definir una idea, relaciones y diseño]
    D --> E{¿Generación de imágenes disponible?}
    E -->|Sí| F[Crear infografía o diapositiva visual individual]
    E -->|No| G[Entregar diseño y prompt; imagen pendiente]
    C --> H[Revisión docente y entrega solicitada]
    F --> H
    G --> H
```

[Apuntes](../skills/apuntes-estudio-creacion/SKILL.md) e
[infografías](../skills/infografias-didacticas-creacion/SKILL.md) complementan los
recorridos anteriores. No se promete una presentación editable. Los borradores
no se incorporan automáticamente al corpus del mapa.

## 11. Cambios en un curso en marcha

**«Actualicé las diapositivas. ¿Qué tengo que volver a comprobar?»**

```mermaid
flowchart TD
    A["Comparar metadatos de los archivos"] --> B{"¿Hay novedades?"}
    B -->|No| C["Reutilizar lo ya verificado"]
    B -->|Sí| D["Avisar de los cambios y de posibles demoras"]
    D --> E["Verificar solo las fuentes pertinentes"]
    E --> F{"¿Cambia una explicación o una respuesta válida?"}
    F -->|Sí| G["Señalar páginas, rúbricas y preguntas afectadas"]
    F -->|No| H["Conservar la revisión y comprobar los enlaces"]
    G --> I["Tú decides qué actualizar"]
```

Consulta la [revisión de coherencia](COHERENCIA.md). Una convocatoria ya
utilizada conserva las condiciones que el alumnado recibió.

## 12. Elegir la vía de devolución en otro campus

```mermaid
flowchart TD
    A["Descarga la plantilla del campus"] --> B{"¿Vas a cambiar la nota?"}
    B -->|Sí| C["Comprueba ID, actividad y escala con dos filas ficticias"]
    B -->|No| D["Conserva las notas originales"]
    C --> E{"¿El campus permite importar texto privado?"}
    D --> E
    E -->|Sí| F["Revisa las columnas antes de publicar"]
    E -->|No| G["Entrega cada comentario por separado"]
    F --> H["Contrasta las notas y la visibilidad"]
    G --> H
```

Consulta [los ejemplos de Canvas, Brightspace y Blackboard Learn Ultra](OTROS-LMS.md#ejemplos-por-plataforma).

Para continuar, consulta [ayuda y siguientes pasos](FLUJOS-DOCENTES.md),
[catálogo de skills](CATALOGO.md) y [ejemplo completo](../examples/recorrido-docente/README.md).
