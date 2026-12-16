---
name: infografias-didacticas-creacion
description: "Crear imágenes didácticas con estilo de boceto a mano para explicar conceptos, procesos o relaciones de cualquier disciplina, a partir de texto o documentos. Usar para diapositivas visuales o infografías; no activar para cualquier explicación textual, gráficos de datos exactos ni maquetación genérica de documentos. Create a hand-drawn educational infographic or a single visual slide explaining a concept, process or relationship. E.g. “Create an infographic about this process.”"
---

# Infografías didácticas: creación

Follow the [language settings](../../docs/LANGUAGES.md) for this task. Example request: **“Create an infographic about this process.”**

Transformar el contenido en una explicación visual con fondo crema, tinta negra irregular, pasteles suaves y espacio en blanco. Por defecto, crear una imagen 16:9 de apoyo a una exposición oral por unidad lógica, con texto en el idioma acordado para el material. Una instrucción explícita de formato, idioma, detalle o estilo prevalece.

Si el docente pide expresamente [español conciso](../espanol-conciso-redaccion/SKILL.md) o [inglés técnico claro](../ingles-tecnico-claro-redaccion/SKILL.md), invocar la skill elegida y aplicarla al texto indicado dentro de este encargo. Una preferencia expresa para el curso rige en el idioma correspondiente.

## Contexto del proyecto

Para materiales del curso, invocar la [revisión de coherencia](../proyecto-docente-revision-coherencia/SKILL.md). Contrastar cifras, unidades, relaciones y rótulos con las fuentes vigentes. Registrar las fuentes de la imagen o del diseño pendiente. No reemplazar una edición del profesor.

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


En `curso-v4`, guardar cada conjunto visual en `Material generado por IA/materiales/<id>/`,
con su `_datos_internos/material-docente.json` de tipo `material` y estado visible en `LEEME.md`.
Separar imágenes para el alumnado de notas docentes cuando las haya. Un prompt
pendiente no acredita una diapositiva creada ni un conjunto listo para entregar.
Respetar los destinos explícitos acordados dentro del contrato común.

## Capacidad disponible

Antes de preparar un lote, comprueba las herramientas reales de la sesión, incluidas las especializadas disponibles. Usa el generador adecuado según sus instrucciones. ImageGen es una opción, nunca un requisito del estilo. Distingue dibujar imágenes de leerlas o maquetar un PDF. Si el docente pide una diapositiva, produce una sola.

En Codex, si falta el generador, reutiliza el diagnóstico del inicio o consulta solo el estado de acceso visible. Con **cuenta de ChatGPT**, comprueba compatibilidad del plan, modelo y configuración cuando sea posible. Con **clave de API**, explica que el acceso estándar puede dejar fuera el generador integrado. Ofrece iniciar sesión con una cuenta compatible si la institución lo permite, usar la API de imágenes por separado o llevar el prompt a otro generador. Si no consta el modo de acceso, pregunta solo si cambia el siguiente paso. No lo deduzcas de una variable de entorno. No cambies la sesión ni leas credenciales. Si el docente cambia de acceso, comprueba otra vez las herramientas.

Si falta la herramienta o falla, aplica el [diagnóstico de imágenes](../../docs/INSTALACION.md#si-no-se-puede-generar-una-imagen). Describe qué pudiste verificar y el error sin datos privados. No atribuyas el problema a Windows, a la cuenta o a una clave sin evidencia. Si es viable, ofrece una vía alternativa por API con autorización previa de envío y coste. Nunca pidas la clave en el chat. No envíes documentos originales. Con permiso, prueba primero una sola imagen y verifica el archivo antes de continuar. Si falla, detén los reintentos y conserva el trabajo útil.

Si no hay generación de imágenes disponible o autorizada, entregar un **brief visual y un prompt reutilizable**, indicando que la imagen queda pendiente. No sustituirla por SVG, HTML, diapositivas vectoriales o una ilustración programática por defecto; esas alternativas requieren que el usuario las elija. No afirmar que se ha generado o inspeccionado una imagen cuando solo existe un prompt.

Para fórmulas, geometría, magnitudes o datos exactos, usar representación verificable con herramientas adecuadas; no confiar a una imagen generativa la exactitud matemática. Si eso cambia el formato solicitado, explicar el punto y resolver la alternativa con el usuario.

## Tipo de imagen

**Apoyo a exposición, predeterminado.** Una única idea principal, tres a cinco anclas visuales, etiquetas de una a cuatro palabras y unas 12–25 palabras visibles en total. Sirve como recordatorio del ponente y estructura para el público. No introducir narración, notas del profesor, definiciones largas ni explicaciones completas.

**Infografía autónoma, cuando se pida.** Comprensible sin narración, con unas 35–70 palabras visibles, de tres a seis bloques y contexto suficiente. Dividir en varias imágenes si el contenido obliga a reducir demasiado la letra. Estos rangos orientan; el texto literal obligatorio puede exigir otra solución.

## Flujo

1. Leer fuentes y extraer estructura. En presentaciones, tratar cada diapositiva como unidad inicial; en documentos, usar secciones y relaciones; en tablas, identificar la comparación y las unidades, sin copiar celdas indiscriminadamente.
2. Decidir audiencia, alcance, tipo e idioma. Mantener términos, acrónimos, unidades, nombres y cifras. Reproducir literalmente cualquier texto que el usuario exija, sin corregirlo o traducirlo silenciosamente.
3. Dividir contenido por idea principal. Construir el brief con título, propósito, etiquetas, relaciones, composición y datos que deben conservarse. Aplicar la [guía de composición](references/composicion.md).
4. Elegir un patrón que explique la relación: proceso, comparación, evolución, capas, ciclo, mapa conceptual o jerarquía. No convertir toda explicación en tarjetas independientes.
5. Preparar el prompt en inglés, manteniendo las etiquetas visibles en el idioma acordado para el material. Incluir siempre estilo obligatorio, elementos que evitar y texto literal. Usar la [plantilla de prompt](references/prompt.md).
6. Generar mediante la capacidad disponible. Si el usuario aporta referencias visuales utilizables, extraer estética y densidad; no copiar su contenido. El plugin no incluye las imágenes de referencia originales de procedencia no documentada.
7. Ver la imagen y revisarla con la [lista de calidad](references/calidad.md): contenido, ortografía, legibilidad, densidad y estilo. Corregir o regenerar cuando aparezcan errores. Si el entorno no permite inspeccionarla, declarar esa revisión pendiente.
8. Entregar una imagen por unidad lógica y mantener una familia visual coherente. Añadir una descripción textual accesible cuando ayude. Si se pide PDF o presentación, generar primero las imágenes y después componer y verificar ese archivo con las capacidades disponibles.

## Estilo obligatorio por defecto

Fondo crema o marfil, contornos negros con irregularidad natural y rellenos muy suaves: amarillo claro, lavanda, azul cielo tenue, menta, melocotón y gris cálido. Letras grandes de aspecto manuscrito; cajas redondeadas cuando sean útiles, flechas dibujadas y pequeños iconos explicativos. Dejar suficiente espacio para que la estructura se perciba de un vistazo.

Evitar aspecto de folleto institucional, cartel corporativo, panel de indicadores, azul dominante, colores saturados, degradados, sombras brillantes, iconos de catálogo, realismo o 3D. Evitar párrafos, microtexto, tablas densas y exceso de recuadros. El tema médico, académico o jurídico no impone por sí solo una estética institucional.

Para elegir el formato, tener en cuenta qué relación necesita ver el alumnado y si una imagen estática permite explicarla.

## Sugerir el siguiente paso

Invocar [Proyecto docente: ayuda](../proyecto-docente-ayuda/SKILL.md) para preparar
el [cierre contextual de los flujos](../../docs/FLUJOS-DOCENTES.md), una sola vez
por respuesta y reutilizando el contexto y las comprobaciones disponibles:
proponer de uno a tres pasos pertinentes basados en resultados comprobados,
sin iniciar otra tarea por el mero hecho de sugerirla. Si solo se pudo entregar diseño y prompt, priorizar completar la imagen cuando exista capacidad. Con imágenes revisadas, ofrecer apuntes o una actividad vinculados, sin prometer presentaciones editables.

En cursos portables aplica la [convención de nombres](../../docs/PORTABLE.md) a las nuevas rutas descriptivas y consulta los espacios configurados. Conserva los originales y los nombres técnicos obligatorios. Para calificaciones sigue la [organización por modalidad](../../docs/ASSESSMENTS.md).
In portable courses use [portable names](../../docs/PORTABLE.md) for new descriptive paths, preserve originals and required technical names, and follow the [assessment layout](../../docs/ASSESSMENTS.md) for grades.


Si se consultó contenido del mapa, el agente principal aplica al cierre la [mejora continua](../../docs/MAPA-DOCENTE.md#mejora-continua) según la modalidad del curso. No repetirla al orientar, mantener el mapa o mostrar vistas.
