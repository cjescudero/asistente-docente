# Revisar manuscritos antes de evaluar

El resultado es un examen digital completo. Conserva preguntas impresas, respuestas manuscritas, apartados, ecuaciones editables, tablas con sus celdas vacías y los dibujos que aportan información. Mantiene el orden y las referencias a las páginas originales, aunque cambie la distribución al imprimir. La revisión de dudas es una etapa de este trabajo.

Pide **«Transcribe estas páginas sin calificarlas. Enséñame una duda cada vez»**. También puedes pedir «Retoma la revisión de ayer» o «Interpreta la solicitud pendiente». El asistente prepara el texto y las imágenes. El profesor decide qué queda escrito.

```mermaid
flowchart TD
 A[Escaneo privado] --> B[Transcripción y recortes sin identificadores]
 B --> C{¿Quedan dudas?}
 C -->|Sí| D[Ver recorte, contexto y texto resaltado]
 D --> E[Confirmar, editar o marcar ilegible]
 D --> F[Pedir otra lectura con una pista]
 F --> G[Propuesta visual y motivo]
 G --> D
 D --> H[Aplazar a la siguiente vuelta]
 H --> C
 E --> C
 C -->|No| I[Cierre explícito y exportación]
 I --> J[Evaluación solo si se solicita]
```

- **Aceptar y guardar** fija el contenido del editor. Pulsar una lectura solo la carga para que la revises. Puedes ampliarla, corregirla o introducir otra. Amplía las imágenes haciendo clic en ellas.
- **Interpretar con IA** pide otra lectura. Puedes indicar «Compara este signo con la primera línea». Si el agente no está esperando, vuelve al mismo chat y escribe «Interpreta la solicitud pendiente». El navegador muestra la propuesta al recibirla. Si no convence, añade otra pista y replantea la misma duda. El asistente conserva la explicación breve de cada propuesta fuera del texto.
- **Aplazar** deja el caso para después del resto. **Marcar ilegible** deja una marca explícita. No implica una penalización.
- Las decisiones y pistas enviadas quedan guardadas. Los cambios sin confirmar en el editor no se guardan. Para continuar, pide al asistente que abra la misma revisión. Si se detuvo el servidor, usa la nueva dirección.
- Abre **Comprobar el documento digital completo**. Compara los enunciados, respuestas, dibujos, fórmulas y tablas con cada original. Si falta contenido, prepara una revisión corregida aparte antes de cerrar. **Cerrar revisión** finaliza la lectura una vez resueltas todas las dudas. Pide «Exporta la transcripción cerrada». Una corrección posterior requiere una nueva revisión separada para preservar la anterior.

## Preparación del agente

Trabaja por documento en un espacio local privado fuera del plugin y del corpus docente. Respeta las restricciones institucionales del anfitrión. La aplicación solo escucha en la dirección local del equipo. No expongas el puerto ni compartas la URL. Un agente remoto y un navegador local pueden estar en equipos distintos. En ese caso revisa en el chat autorizado o utiliza un entorno local. El servidor no envía documentos a proveedores ni incluye un modelo. El análisis visual depende de las capacidades y del tratamiento de datos del anfitrión. Si no está autorizado para leer las imágenes, mantén la revisión manual.

1. Conserva el vínculo privado entre código de documento, original y página fuera de la transcripción. Separa portadas y duplicados sin tocar los originales. Verifica que no pierdes respuestas. Si partes de PDF, renderiza localmente las páginas con una herramienta disponible. Extrae de la misma página una región ajustada y otra con texto circundante. No reconstruyas trazos. Conserva los dibujos como recortes originales. Desidentifica de forma irreversible imágenes de trabajo, texto, etiquetas, nombres de archivo y metadatos. Comprueba visualmente el resultado. La escritura puede ser identificable incluso sin nombres.
2. En una carpeta nueva coloca solo las imágenes necesarias y `revision.json` en UTF-8. Esta es una muestra sintética que omite la portada y conserva el número original.

```json
{
  "language": "es",
  "anonymized": true,
  "pages": [
    {
      "page": 2,
      "parts": [
        {
          "heading": "1. Medidas"
        },
        {
          "equation": [
            "x = ",
            {
              "id": "a",
              "text": "7",
              "choices": [
                "7",
                "1"
              ],
              "crop": "a.png",
              "context": "context.png"
            }
          ]
        },
        "    ",
        {
          "equation": [
            "y = ",
            {
              "id": "b",
              "text": "1",
              "choices": [
                "1",
                "7"
              ],
              "crop": "b.png",
              "context": "context.png"
            }
          ]
        },
        "\n",
        {
          "drawing": "fig.png"
        }
      ]
    },
    {
      "page": 3,
      "parts": [
        {
          "heading": "2. Área"
        },
        {
          "equation": "A=\\frac{x y}{2}"
        },
        "\n",
        {
          "header": true,
          "table": [
            [
              "x",
              "y",
              "A"
            ],
            [
              "4",
              "3",
              "6"
            ],
            [
              "8",
              "2",
              ""
            ]
          ]
        }
      ]
    }
  ]
}
```

El asistente prepara estos bloques en el orden de lectura, sin convertir toda la página en una captura.

| Contenido | Representación digital |
| --- | --- |
| Enunciados y respuestas | Texto literal. Para títulos y apartados, `heading`. No inventes rótulos ni completes respuestas en blanco. |
| Fórmulas | `equation` en LaTeX sin delimitadores. Puede ser una secuencia de cadenas y dudas. Verifica fracciones, exponentes, raíces, índices, signos y unidades con el original. |
| Tablas | `table` contiene filas de igual longitud. Indica con `header` si la primera es cabecera. Conserva las celdas vacías con `""`. Una celda admite texto, ecuaciones, dudas o una secuencia de estos elementos. |
| Dibujos y gráficos | Inserta `drawing` en el punto correspondiente con la imagen original anonimizada. Conserva escala, ejes, flechas, conexiones y anotaciones. Omite adornos sin información. |
| Estructuras complejas | Si una fórmula es incierta o hay celdas combinadas, conserva el recorte además de digitalizar la parte verificable. Advierte por separado de las limitaciones sin alterar lo escrito. |

3. Usa páginas crecientes, texto literal con espacios y saltos, dibujos y dudas en orden. Cada duda lleva un identificador único, la lectura provisional o `[?]`, de cero a ocho opciones y dos imágenes distintas. Los nombres de imagen admiten letras ASCII, números, guiones y guion bajo, con extensión `.jpg`, `.jpeg` o `.png`. Elige `es` o `en` para la interfaz. Verifica antes de marcar `anonymized`. El programa exige esa declaración, pero no detecta automáticamente identidades. No introduzcas comentarios en las partes literales.
4. Abre la revisión desde la raíz del plugin con Python 3.10 o posterior. Sustituye RUTA por la carpeta privada. Mantén el proceso abierto y facilita al profesor el enlace temporal impreso. No ejecutes archivos procedentes de una entrega.

```sh
python scripts/manuscritos.py serve RUTA
```

La primera apertura congela el documento en `revision.sqlite3` y registra huellas de imágenes. Las siguientes recuperan ese estado. No edites la entrada para cambiar una revisión iniciada. No sincronices la base abierta entre equipos. Detén el servidor al finalizar.

## Interpretación asistida

Si el chat permite esperar durante una revisión acompañada, ejecuta `python scripts/manuscritos.py pending RUTA --wait 60`. El comando termina al recibir la petición, agotar el tiempo o quedar sin dudas. No instales tareas en segundo plano. Si el profesor vuelve al chat, usa directamente:

```sh
python scripts/manuscritos.py pending RUTA
```

Abre el recorte y la imagen contextual de la salida. Lee el fragmento resaltado, los pasajes adyacentes y todas las rondas. Sigue la [skill de revisión](../skills/manuscritos-revision/SKILL.md). Envía por entrada estándar UTF-8 a `python scripts/manuscritos.py reply RUTA` un objeto como el siguiente, usando el identificador y la revisión que acabas de recibir.

```json
{"revision":1,"id":"a","options":["7"],"reason":"El trazo descendente lleva una barra transversal. El 1 de la derecha carece de ella."}
```

Ofrece primero la mejor lectura. Si persiste la ambigüedad, proporciona alternativas literales o una propuesta explícita de ilegible. El motivo queda fuera de las opciones. Ante otra pista, vuelve a comparar ambas imágenes y explica el cambio. Si la revisión ha avanzado, recupera el estado vigente y descarta la propuesta antigua. No uses las acciones del navegador para decidir por el profesor. La interfaz se actualiza mientras espera una propuesta. En ausencia de visión, explica esa limitación y ofrece revisar las alternativas anteriores manualmente o aplazar.

## Cierre y entrega

Cuando el profesor haya cerrado, exporta a un destino privado nuevo cuyo padre exista:

```sh
python scripts/manuscritos.py export RUTA SALIDA --pdf
```

Entrega `document.md` con los dibujos en la misma carpeta, `document.html` autónomo para navegar por página y `document.pdf` si el motor está disponible. Con `--pdf` revisa el resultado `pdf` y la representación visual. Si queda pendiente, conserva el HTML y Markdown. La vista usa MathJax local. El Markdown conserva las ecuaciones editables y las tablas, incluso sin cabecera mediante HTML. No prometas una reproducción idéntica de la maquetación.

Comprueba `transcription.txt` y `transcription.json` y los dibujos referenciados. El JSON conserva el número de página, el orden, los identificadores de dudas y las marcas de ilegibilidad. Los recortes de contexto, la base, las pistas y las explicaciones se quedan en la carpeta privada. Si se solicita calificar, usa [Actividades: evaluación](../skills/actividades-evaluacion/SKILL.md) por separado. No reutilices datos personales en otros proyectos.

## Ejemplo ficticio

Con una ruta nueva fuera del plugin, crea dos páginas con símbolos simulados, una tabla, una fracción y un dibujo sin datos de personas. El ejemplo reproduce las dos dudas del JSON anterior. Prueba pedir dos lecturas del primer signo, aplazarlo, marcar el segundo ilegible y volver a abrir. Acepta la primera lectura, cierra y exporta. Comprueba que el resultado contiene el dibujo y ninguna pista.

```sh
python examples/manuscritos/demo.py RUTA
python scripts/manuscritos.py serve RUTA
```

## English quick start

The default deliverable is the complete digitised exam with editable equations, tables, original figures, page references, Markdown, standalone HTML and PDF when available. Ask “Transcribe these handwritten pages without grading. Show me one uncertain reading at a time.” For the synthetic example use `python examples/manuscritos/demo.py PATH --language en`, then `python scripts/manuscritos.py serve PATH`. Open the private local link. Compare both images, select a reading or edit it, then confirm. You can defer an item or mark it illegible. To request a visual proposal, add a hint and click **Interpret with AI**. If the agent is not waiting, ask it to “Interpret the pending request”. Repeat as needed. Only your confirmed readings enter the transcript. Reopen the same directory to resume, explicitly close and ask for an export. Assessment is a separate task.
