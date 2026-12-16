---
name: apuntes-estudio-creacion
description: "Crear o revisar apuntes teóricos, guías de estudio y síntesis conceptuales a partir de materiales de una asignatura de cualquier disciplina. No usar para resolver evaluaciones reservadas, redactar enunciados, corregir entregas ni generar bancos GIFT. Create or revise student study notes from course materials at the requested level. E.g. “Write study notes for this unit.”"
---

# Apuntes estudio: creación

Follow the [language settings](../../docs/LANGUAGES.md) for this task. Example request: **“Write study notes for this unit.”**

Producir un documento autónomo que ayude a comprender y relacionar los conceptos del bloque pedido. El nivel y la profundidad proceden del curso y del encargo, no de una disciplina predeterminada.

Esta skill crea materiales de aprendizaje para el alumnado. Cuando exista un Mapa docente, usarlo para localizar las fuentes pertinentes y contrastar con ellas la explicación. No crear ni mantener aquí el inventario, la wiki o el grafo del curso; esas tareas corresponden a [crear el Mapa docente](../mapa-docente-creacion-visualizacion/SKILL.md).

Si el docente pide expresamente [español conciso](../espanol-conciso-redaccion/SKILL.md) o [inglés técnico claro](../ingles-tecnico-claro-redaccion/SKILL.md), invocar la skill elegida y aplicarla al texto indicado dentro de este encargo. Una preferencia expresa para el curso rige en el idioma correspondiente.

## Contexto del proyecto

Al trabajar con un curso, invocar la [revisión de coherencia](../proyecto-docente-revision-coherencia/SKILL.md). Comprobar qué temas y definiciones siguen vigentes, contrastar las páginas afectadas con los originales y registrar las dependencias de los apuntes al cerrar. Conservar las ediciones manuales del profesor.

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

En `curso-v4`, guardar los apuntes en `Material generado por IA/materiales/<id>/`, con
`_datos_internos/material-docente.json` de tipo `material` y estado visible en `LEEME.md`.
Separar notas reservadas de los documentos estudiantiles. Mantener la misma
ubicación cuando los apuntes sirvan después de fuente para otro encargo.
Respetar los destinos explícitos acordados dentro del contrato común.

## Flujo

1. Delimitar tema, audiencia y fuentes. Leer los materiales necesarios completos y, si existen, apuntes de la misma serie para conservar notación y continuidad. Priorizar fuentes vigentes autorizadas frente a bancos o cuestionarios anteriores.
2. Extraer conceptos, definiciones, relaciones, supuestos, fórmulas y controversias pertinentes. Distinguir conocimientos de la materia, ejemplos y opiniones atribuidas.
3. Organizar la explicación desde una idea central: propósito del tema, desarrollo por conceptos y relaciones con conocimientos previos. Añadir un glosario solo si reduce una dificultad real.
4. Respetar el idioma del encargo o del curso. Explicar nuevos símbolos y condiciones de validez; conservar el rigor adecuado al lector. Un apunte de filosofía puede necesitar argumentos y objeciones; uno de química, modelos, unidades y límites.
5. Incorporar ejemplos breves que resuelvan dificultades concretas. Si las fuentes son prácticas evaluadas, extraer la teoría sin copiar soluciones reservadas ni convertir el apunte en una secuencia para superar esa evaluación.
6. Revisar cobertura, atribuciones, consistencia de términos y exactitud contra las fuentes. Mantener referencias suficientes para comprobar afirmaciones especializadas o citas; no inventar bibliografía.
7. Entregar Markdown y PDF por defecto mediante `python "$ASISTENTE_DOCENTE/scripts/docencia.py" render-markdown apuntes.md --output salida`. Localizar la raíz instalada del plugin en `ASISTENTE_DOCENTE` y resolver entradas y salidas en el espacio del curso; consultar [uso](../../docs/USO.md). Identificar cualquier PDF pendiente de renderizar o revisar.

## Alcance y calidad

- Simplificar lenguaje no autoriza a convertir una reescritura completa en un resumen ni a eliminar excepciones.
- Respetar una estructura solicitada; si no la hay, preferir pocos apartados que sigan el razonamiento. No añadir instrucciones dirigidas a agentes dentro de los apuntes del estudiante.
- Mantener el mismo término y símbolo para un concepto. Diferenciar correlación y causa, hipótesis y evidencia, modelo y realidad.
- No añadir prompts, casillas de entrega, soluciones de evaluación o metadiscusión sobre el material fuente salvo petición expresa.
- Si el encargo requiere una demostración o un ejemplo resuelto de aprendizaje, puede incluirse cuando no revele una evaluación reservada y forme parte del alcance.

Para un apoyo visual complementario, consultar [infografías didácticas](../infografias-didacticas-creacion/SKILL.md), sin sustituir por una imagen el documento solicitado.

## Sugerir el siguiente paso

Invocar [Proyecto docente: ayuda](../proyecto-docente-ayuda/SKILL.md) para preparar
el [cierre contextual de los flujos](../../docs/FLUJOS-DOCENTES.md), una sola vez
por respuesta y reutilizando el contexto y las comprobaciones disponibles:
proponer de uno a tres pasos pertinentes basados en resultados comprobados,
sin iniciar otra tarea por el mero hecho de sugerirla. Ofrecer una actividad, un banco o diapositivas visuales individuales apoyados en los apuntes, comprobando si ya existen resultados relacionados antes de proponer crearlos.

En cursos portables aplica la [convención de nombres](../../docs/PORTABLE.md) a las nuevas rutas descriptivas y consulta los espacios configurados. Conserva los originales y los nombres técnicos obligatorios. Para calificaciones sigue la [organización por modalidad](../../docs/ASSESSMENTS.md).
In portable courses use [portable names](../../docs/PORTABLE.md) for new descriptive paths, preserve originals and required technical names, and follow the [assessment layout](../../docs/ASSESSMENTS.md) for grades.


Si se consultó contenido del mapa, el agente principal aplica al cierre la [mejora continua](../../docs/MAPA-DOCENTE.md#mejora-continua) según la modalidad del curso. No repetirla al orientar, mantener el mapa o mostrar vistas.
