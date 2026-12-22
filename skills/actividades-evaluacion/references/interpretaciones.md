# Interpretaciones admisibles del enunciado

Aplicar al valorar una sola entrega y antes de comparar un lote. Reutilizar la lectura del ejercicio. Si la consulta solo pide mostrar notas, revisar marcas o editar comentarios, mantener las decisiones vigentes y comunicar por separado cualquier contradicción detectada.

## Antes de descontar

1. Citar la petición literal y las condiciones vigentes de la convocatoria. Separar exigencias obligatorias de ejemplos, pistas, convenciones del solucionario y preferencias del corrector. Localizar la fuente que da carácter obligatorio a cada condición.
2. Verificar las [evidencias complementarias entre ejercicios relacionados](evidencias.md). Leer el ejercicio completo, también las fórmulas, dibujos, anexos y continuaciones. Relacionar las evidencias repartidas entre apartados con los indicadores que realmente acreditan. Una lectura alternativa debe explicar lo escrito sin añadir pasos, razones o resultados ausentes. Si falta una página o hay un trazo decisivo dudoso, dejar pendiente el indicador y resolver la lectura por separado.
3. Preguntarse qué interpretación razonable sostiene la respuesta. Comprobar si el método, el sentido de los términos, los supuestos y la representación son compatibles con lo pedido. Aceptar métodos equivalentes, otras terminologías precisas y cualquier formato, precisión o supuesto que se haya dejado abierto y resulte defendible. Si la pregunta pide justificar, un resultado correcto aislado no demuestra esa justificación.
4. Si se demuestra lo esencial, dar el máximo del indicador. Si queda un descuento, citar la exigencia concreta y explicar por qué las lecturas defendibles no la satisfacen. Distinguir error comprobable de ambigüedad de la pregunta. Una regla clara incumplida se aplica según la rúbrica. Si dos instrucciones obligatorias se contradicen o la rúbrica impone algo incompatible con el enunciado, mostrar ambas citas al profesor y dejar pendiente solo la decisión afectada. Un ejemplo orientativo diferente no genera ese conflicto.
5. Registrar la decisión por indicador en el informe privado. Al descubrir otra lectura válida, revisar también los casos equivalentes ya examinados. Después, [calibrar el lote](calibracion.md) cuando proceda. Aplicar la decisión al resultado, la explicación individual y las marcas de la copia anotada. Retirar descuentos y observaciones incompatibles, sin divulgar comparaciones ni comentarios internos. Si se trata de una nota ya validada, consultar antes de modificarla.

## Entregas encadenadas

Documentar por separado qué se acreditó al vencimiento inicial, qué se subsanó después y qué competencia demuestra ahora el estudiante. Citar la evidencia de cada fase. No trasladar automáticamente un mérito posterior al cumplimiento inicial ni penalizar dos veces el mismo defecto. Aplicar a cada fase su rúbrica. Registrar cualquier excepción expresa del profesor con su condición y alcance (actividad, convocatoria, fase y casos cubiertos). No extrapolarla ni inventar un porcentaje de descuento. Si las condiciones de recuperación no están claras y afectan a los puntos, preguntar y dejar esa parte pendiente.

## Registro mínimo

En Markdown, incluir petición literal, lectura examinada, evidencia y localizador, decisión y motivo. Para el informe de calibración se puede usar el objeto opcional `interpretation` de la fila. Conservar `evidence` y `reason` en la fila. El registro privado no se copia al CSV ni al PDF anotado.

| Campo | Contenido |
| --- | --- |
| `prompt`, `reading` | Cita literal con condiciones y lectura defendible examinada. |
| `decision` | `essential` si acredita lo esencial, `unmet` si hay una carencia verificable, `conflict` si debe resolver una incompatibilidad el profesor, `unresolved` si falta evidencia decisiva. |
| `requirement` | Obligatorio para una carencia o conflicto. Identificar la exigencia incumplida o las dos reglas incompatibles y sus fuentes. |
| `initial`, `remedy` | Si se comparan fases, documentar ambas, incluida cualquier subsanación no acreditada. |
| `exception`, `scope` | Si existe una excepción docente, anotar juntos la decisión expresa y su alcance. |

La utilidad comprueba la coherencia del registro con los puntos vigentes. La decisión pedagógica corresponde al agente y al profesor. Para filas sin este objeto, mantener el motivo y la evidencia ya registrados. En una corrección nueva documentar la lectura incluso si no se utiliza JSON.

## Casos ficticios de contraste

- **«Determina la pendiente y justifica el resultado».** El ejemplo usa derivadas. El dibujo de otro apartado indica dos puntos de la recta y la fórmula muestra el cociente de incrementos. Si el cálculo es correcto, máximo. Si solo aparece el valor, falta la justificación solicitada, incluso admitiendo el método gráfico.
- **«Estima el porcentaje».** Una fracción equivalente expresada como porcentaje con decimales razonables no pierde puntos por diferir del redondeo del ejemplo. Si se pedían expresamente dos decimales, valorar ese requisito según la rúbrica. Si la hoja obliga a redondear a enteros y la rúbrica exige dos decimales para la misma respuesta, consultar antes de descontar.
- **«Contrasta dos fuentes».** Una cronología comparada puede satisfacer la petición aunque la solución sea un ensayo. Si la primera entrega solo citaba una fuente y la defensa añade la segunda, registrar ambos hechos. Una autorización expresa para completar el contraste en esa defensa solo alcanza los casos indicados.
