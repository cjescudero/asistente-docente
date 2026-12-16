# Mi campus utiliza otro LMS

Puedes aprovechar las actividades, rúbricas, bancos y modelos del asistente aunque tu campus no utilice Moodle. Empieza por una de estas peticiones.

- **«Uso Canvas. Explícame cómo devolver notas y comentarios sin cambiar otras actividades».**
- **«Quiero recoger en Brightspace las respuestas de un cuestionario en papel. Enséñame una prueba con dos preguntas».**
- **«Mi universidad usa Blackboard Learn Ultra. Tengo estas cabeceras sin datos personales. ¿Qué columnas debo conservar?»**

El profesor maneja el campus y confirma cada paso. El asistente guía y prepara el trabajo local. Los procedimientos de intercambio implementados son los de [Moodle](MOODLE.md). Las demás plataformas requieren verificar su propia plantilla, sus permisos y su forma de calificar. Esta guía ofrece equivalencias y alternativas manuales. El plugin no incorpora un conversor a QTI ni exportadores nativos para todos los campus.

## Qué necesito hacer

| En Moodle | Busca en tu campus | Qué debes comprobar |
| --- | --- | --- |
| Descargar entregas de una tarea | Trabajos enviados, archivos de la actividad o bandeja de entregas | Actividad, convocatoria, grupos, intentos y un identificador inequívoco. |
| Exportar el libro | Calificaciones, libro de notas o centro de calificaciones | Qué columnas se pueden volver a importar y en qué escala. |
| Devolver observaciones | Comentario privado de la entrega o del intento | Si el texto se puede importar por separado de la nota y cuándo se publica. |
| Importar un banco GIFT | Biblioteca de preguntas, banco de ítems o editor de pruebas | Formatos y tipos admitidos. Importar preguntas y habilitar una prueba son pasos distintos. |
| Consultar resultados | Informe de intentos, respuestas o análisis por pregunta | Si identifica persona, modelo, intento, pregunta y puntuación. Un promedio del grupo resulta insuficiente. |

## Devolver notas y comentarios

```mermaid
flowchart TD
    A["Exporta la actividad y conserva el original"] --> B["Prueba la copia con dos personas ficticias"]
    B --> C{"¿El campus reconoce el ID y la columna?"}
    C -->|No| D["Revisa las cabeceras antes de subir nada"]
    D --> B
    C -->|Sí| E{"¿Admite comentarios privados en el archivo?"}
    E -->|Sí| F["Revisa la vista previa y la publicación"]
    E -->|No| G["Devuelve cada comentario en su entrega"]
    F --> H["Comprueba qué ve cada estudiante"]
    G --> H
```

1. **Descarga el archivo del propio campus.** Trabaja con una copia. Para estudiar el formato bastan las cabeceras y dos filas ficticias. Mantén fuera de la wiki entregas, calificaciones y datos personales.
2. **Identifica la columna de la actividad.** Conserva el identificador real como texto, incluidos ceros iniciales, la escala, la codificación y el separador. Verifica los miembros de cada grupo y la política de intentos. Si una persona aparece dos veces o falta una correspondencia, resuélvelo antes de importar. Una celda vacía puede borrar una nota en algunos sistemas.
3. **Distingue los encargos.** Para evaluar una actividad, contrasta evidencias y criterios de la [convocatoria](CONVOCATORIAS.md) y revisa la nota propuesta. Para comentar un cuestionario ya corregido, conserva su nota. Si el CSV admite solo puntuaciones, evita volver a subirlo para añadir texto. Usa el comentario privado individual o adjunta un informe en el espacio de cada estudiante.
4. **Prueba antes de publicar.** Usa un curso de pruebas con datos ficticios. Revisa cambios previstos, avisos automáticos, visibilidad y columnas ajenas. Tras la operación autorizada, vuelve a exportar y compara por identificador. Confirma la visibilidad de un comentario desde la vista adecuada. Evita adjuntar un archivo de grupo con notas individuales.

**Ejemplo de comprobación, no de archivo de importación**

| ID ficticio | Nota previa | Encargo | Resultado esperado |
| --- | --- | --- | --- |
| 0041 | 7,5 | Añadir una observación al cuestionario | Conserva 7,5. Solo esta persona ve su comentario. |
| 0042 | Sin intento | Ninguno | Sin nota nueva y sin comentario. |
| 0043 | Dos intentos | Sin criterio de selección | Resolver qué intento corresponde antes de importar. |

## Recoger respuestas de un modelo impreso

```mermaid
flowchart TD
    A["Modelo impreso y manifiesto privado"] --> B["Prepara una prueba oculta con dos preguntas"]
    B --> C{"¿Se mantienen el orden y las letras?"}
    C -->|No| D["Usa una hoja de respuestas identificada"]
    C -->|Sí| E{"¿El cálculo coincide con la clave?"}
    E -->|No| F["Recoge respuestas sin publicar notas y revisa el cálculo"]
    E -->|Sí| G["Repite los controles en cada modelo completo"]
    G --> H["Habilita solo el modelo que corresponde"]
    F --> I["Valida una corrección local antes de devolver resultados"]
    D --> I
```

**Objetivo.** La persona que responde ve «Pregunta 01» y «Respuesta A», «Respuesta B»… El enunciado y el contenido de cada opción están en el papel. El archivo ofuscado incluye claves de corrección y se reserva al profesor. La ofuscación reduce el texto que aparece en pantalla. El alumnado sigue necesitando acceso al enunciado y tiempo para transcribir.

1. Crea **una prueba oculta por modelo**. Usa el nombre del modelo del manifiesto. Si tu campus ofrece una importación compatible, prueba primero con un modelo pequeño. En otro caso crea las preguntas en el editor nativo, con etiquetas neutras y las claves privadas. Cambiar la extensión de GIFT no convierte el archivo.
2. Desactiva los sorteos de bancos, la mezcla de preguntas, secciones y respuestas, también dentro de cada ítem. Comprueba los números y las letras tras guardar. No deduzcas la posición del orden en que se importaron los registros.
3. Elige el tipo de respuesta adecuado. Una opción y verdadero/falso requieren dos o más etiquetas en el orden del papel. Selección múltiple requiere casillas, pesos parciales y el tratamiento acordado de errores. Una numérica necesita entrada de valor, separador decimal y tolerancia comprobados. Si el campus no conserva una regla, contrasta los [criterios de puntuación](PUNTUACION-CUESTIONARIOS.md) antes de usar esa vía.
4. Limita la revisión de claves, explicaciones y soluciones durante la prueba. Comprueba también la pantalla posterior al envío. Acuerda accesibilidad, tiempo de transcripción y cómo asignar cada modelo.
5. Con un intento ficticio comprueba lo que se ve, lo que se guarda y lo que se exporta. Prueba acierto, error, respuesta parcial, blanco y límites numéricos cuando proceda. Compara los resultados con el manifiesto. Repite el contraste para **cada posición de cada modelo** antes de habilitarlo.

**Prueba de dos preguntas.** En el modelo 02 de prueba, la 01 admite una respuesta y la 02 admite varias. Elige B y después A y C. Al exportar deben recuperarse el modelo 02, el mismo intento, 01 → B y 02 → A y C. Si la exportación guarda identificadores internos en lugar de letras, conserva la equivalencia verificada. Un segundo intento con una respuesta errónea permite comprobar si el campus recorta los valores negativos.

Si el orden cambia o el sistema no permite recuperar las respuestas con fiabilidad, usa una hoja identificada en papel. Si puedes recoger respuestas fiables pero falla la puntuación, evita publicar un cálculo incorrecto. Acuerda con el docente un método local verificable y revisa una muestra. Para devolver feedback conceptual hacen falta resultados por pregunta y las correspondencias originales. Si solo tienes una nota total, solicita el detalle o limita el comentario a lo que la evidencia permite afirmar.

## Ejemplos por plataforma

| Campus | Notas y comentarios | Preguntas ofuscadas |
| --- | --- | --- |
| **Canvas** | Parte del [CSV de Gradebook](https://community.instructure.com/en/instructure/kb/articles/660862-how-do-i-import-grades-in-the-gradebook). Permite actualizar notas. Los comentarios se dejan por separado, por ejemplo, en SpeedGrader. Revisa las cabeceras para evitar crear otra actividad. | [New Quizzes admite paquetes QTI para crear pruebas](https://community.instructure.com/en/instructure/kb/articles/661050-how-do-i-import-a-quiz-from-a-qti-package-in-new-quizzes). Con el GIFT del plugin, usa el editor manual o una conversión institucional ya verificada. Desactiva [Shuffle Questions y Shuffle Answers](https://community.instructure.com/en/instructure/kb/articles/661070-how-do-i-manage-settings-for-a-quiz-in-new-quizzes). |
| **D2L Brightspace** | Descarga la [plantilla de Grades](https://community.d2l.com/brightspace/kb/articles/5194-import-grades-and-grade-items). Conserva el identificador, la cabecera exacta y el indicador final. Comprueba la publicación de resultados en las actividades asociadas. Un campo de texto de calificación no equivale por sí mismo a un comentario privado. | [Question Library](https://community.d2l.com/brightspace/kb/articles/3411-question-library) ofrece una plantilla CSV específica para algunos tipos. Es distinta del CSV de notas. Comprueba las numéricas en el editor. Revisa también la mezcla dentro de cada sección. |
| **Blackboard Learn Ultra** | [Descarga el libro](https://help.anthology.com/Blackboard/Instructor/en/grading/work-offline-with-grade-data/download-grades-from-gradebook.html) y verifica el alcance. La descarga completa no incluye comentarios. [Al subir notas](https://help.anthology.com/Blackboard/Instructor/en/grading/work-offline-with-grade-data/upload-a-file-to-gradebook.html) puede haber anulaciones o ser necesario volver a publicarlas. Trata el texto por separado salvo que tu flujo lo admita expresamente. | [La carga de preguntas](https://help.anthology.com/blackboard/instructor/en/assessments/questions/reuse-questions/upload-or-import-questions.html) utiliza un TXT con tabulaciones y una sintaxis propia. Prueba el editor o el formato admitido, verifica las claves y evita selecciones aleatorias. |
| **Otro LMS** | Solicita el nombre, versión o modalidad solo si afecta al paso. Examina la plantilla sin datos personales. Si no hay importación, entrega al profesor una lista privada para transcripción y comprobación individual. | Empieza por dos preguntas en el editor, comprueba los resultados que realmente exporta y conserva una alternativa en papel. |

## Cómo acompaña el asistente

Explica un paso y el resultado que se debe observar. Espera la respuesta del profesor antes de avanzar. Si falta una opción, adapta la guía a lo que se ve en ese campus. No pidas credenciales ni ofrezcas controlar el navegador. Distingue entre una correspondencia propuesta, un archivo validado localmente y una prueba real de importación. Para explicar el proceso basta una muestra ficticia.

**In English.** Ask “I use a different LMS. Show me how to test a masked paper quiz and return private feedback.” The assistant can explain the process in English. Start with a two-question test, the platform’s own grade export and fictional users. Match each form, item, answer and score against the paper version. If the grade import cannot carry private feedback, return comments on each submission separately. The plugin’s built-in export tools target Moodle.

[Volver a los recorridos](ESQUEMAS-PROCESOS.md) · [Guía de calificaciones](CALIFICACIONES.md) · [Moodle](MOODLE.md)
