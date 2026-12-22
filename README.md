# Asistente docente / Teaching Assistant

[![DOI permanente en Zenodo](https://zenodo.org/badge/DOI/10.5281/zenodo.23454378.svg)](https://doi.org/10.5281/zenodo.23454378) · [Cómo citar el plugin](#cómo-citar-el-plugin)

[Estructura portable y migración](docs/PORTABLE.md)

[English — Installation and first course](README.en.md) · Español

Quince skills para organizar fuentes, crear materiales, evaluar y devolver feedback en
cualquier asignatura. Puedes usar las mismas skills en **ChatGPT Work**,
**Codex**, **Claude Cowork**, **Claude Code** y **OpenCode 2.x**.
El proyecto se distribuye bajo [MIT](LICENSE).
[Instalación y primer uso](docs/INSTALACION.md) ·
[Esquemas de los procesos](docs/ESQUEMAS-PROCESOS.md) ·
[Descargas y novedades](https://github.com/cjescudero/asistente-docente/releases) ·
[Repositorio](https://github.com/cjescudero/asistente-docente).

Las skills cubren actividades, cuestionarios, mapa y proyecto docente, además de
apuntes, apoyos visuales y redacción en español e inglés. Consulta sus
[nombres y funciones](docs/CATALOGO.md).

**¿Quieres ver cómo funciona?** [Descarga la guía visual](https://github.com/cjescudero/asistente-docente/releases/latest/download/ayuda-visual.html)
y abre el HTML en tu navegador. Elige un proceso y tu campus. También puedes
pedir «Explícame con un diagrama cómo devolver las notas». Si utilizas
[otro LMS](docs/OTROS-LMS.md), encontrarás alternativas a los pasos de Moodle.

Incluye ayuda contextual, bancos con preguntas principales y variantes, cuatro
modelos de cuestionario por defecto y una wiki explicativa. Consulta el
[ejemplo de variantes](examples/cuestionarios-variantes/README.md).

Puedes conversar en un idioma y preparar los materiales en otro. Por ejemplo, pide **«Háblame en español y prepara los apuntes en inglés»**. Para empezar directamente en inglés, escribe **“Set up my course”**. [Ejemplo de curso bilingüe](examples/bilingual-course/README.md).

## Inicio rápido

**Asistente docente se distribuye desde GitHub.** En ChatGPT, Codex y Claude,
añade el marketplace del repositorio para instalar el plugin. En OpenCode,
carga las skills desde una copia local.

### Instalación en ChatGPT

Primero, una persona con **permisos de administración** debe incorporarlo al
espacio de trabajo de ChatGPT:

1. Abrir la [consola de administración de ChatGPT](https://admin.openai.com)
   y elegir el espacio de trabajo.
2. Entrar en **Plugins → Añadir → Importar marketplace**.
3. Introducir `https://github.com/cjescudero/asistente-docente` como origen y
   **dejar vacío el campo Ruta**.
4. Importar el marketplace, autorizar GitHub si se solicita y habilitar
   **Asistente docente** para los profesores.

Después, el profesor puede abrir **Plugins**, elegir la sección de su espacio
de trabajo e instalar **Asistente docente**. Si no tienes permisos de
administración, facilita el enlace del repositorio al responsable de tu
organización para que realice esa configuración inicial.
[Procedimiento oficial de importación](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github).

Si utilizas una cuenta individual sin espacio de trabajo administrado, consulta
la [alternativa avanzada con Codex](docs/INSTALACION.md#codex-cli).

### Instalación en Claude

1. Abre **Personalizar → Plugins**. En Cowork, entra primero en **Cowork**.
2. Elige **Agregar → Agregar mercado → Agregar desde un repositorio**.
3. Introduce `https://github.com/cjescudero/asistente-docente` y añade el marketplace.
4. En **Descubrir**, selecciona **Asistente docente** (puede aparecer como
   `asistente-docente`) del marketplace que acabas de añadir y pulsa **Agregar**
   para instalarlo.

Esos son los nombres de la [ayuda oficial en español de Claude](https://support.claude.com/es/articles/13837440-usar-plugins-en-claude).
En inglés: **Customize → Plugins → Add → Add marketplace → Add from a repository**.
Si tu organización restringe los marketplaces, pide al responsable que autorice
esta fuente.

### Instalación en OpenCode 2.x

Guarda una copia completa de Asistente docente y añade la ruta de su carpeta
`skills/` al `opencode.json` del curso. Añade la ruta a la lista `skills`. [Cómo cargar las skills en OpenCode](docs/INSTALACION.md#opencode).

### Primer uso

Tras la instalación, abre una conversación o inicia una sesión en la carpeta del
curso. Escribe **«Inicia mi proyecto docente»**.

Al empezar, el asistente [comprueba las herramientas disponibles](docs/INSTALACION.md#comprobación-de-herramientas-al-iniciar). Si falta alguna, te explica para qué sirve y te ofrece instalarla con tu permiso cuando sea posible. También puede guiarte paso a paso en Windows, macOS o Linux. Puedes dejar los complementos para más adelante.

Puedes empezar en una carpeta con materiales. El asistente te ofrece [tres opciones](docs/PROYECTO-DOCENTE.md#elegir-cómo-organizar-las-carpetas) en orden de recomendación.

1. Organizarlos por contenido en **Material docente** para distinguir los originales de lo generado por IA.
2. Moverlos a **Material docente** manteniendo intacta tu estructura.
3. Dejarlos en su sitio. Las carpetas nuevas aparecerán junto a las originales, lo que puede dificultar distinguirlas.

Antes de mover nada, el asistente te muestra las rutas para que las apruebes. En una carpeta vacía se crea desde el primer día el [árbol numerado completo](docs/PROYECTO-DOCENTE.md#propuesta-de-estructura-numerada-en-español), incluidas las subcarpetas vacías. El asistente crea automáticamente `AGENTS.md` con las instrucciones del curso si falta. Puedes aportar los materiales después, uno a uno, en un ZIP o directamente en la carpeta. Cuando tengas fuentes, pide «Crea el mapa docente».

Puedes elegir por separado los idiomas de conversación, carpetas y materiales. Por ejemplo, «Háblame en español, usa carpetas en inglés y redacta los apuntes en español».

En ChatGPT y Claude, comprueba que tu espacio de trabajo haya sincronizado
el marketplace tras una actualización. En OpenCode, actualiza tu copia local
y abre una sesión nueva.
[Guía para el profesor](docs/PROYECTO-DOCENTE.md).

<a href="https://github.com/cjescudero/asistente-docente">
  <img src="assets/qr-repositorio.png" alt="Código QR del repositorio de Asistente docente en GitHub" width="288" height="288">
</a>

Escanea el QR para abrir el repositorio. [Descargar el QR en PNG](assets/qr-repositorio.png)
para usarlo en presentaciones.

## Revisar manuscritos

Pide «Digitaliza este examen completo y muéstrame las dudas una a una». Recibirás los enunciados y las respuestas con ecuaciones editables, tablas y dibujos en Markdown, HTML y, si está disponible, PDF. La [aplicación local de revisión](docs/MANUSCRITOS.md) permite comparar cada fragmento con el escaneo, pedir otra lectura, aplazarlo y reanudar después. El profesor confirma el texto antes de cualquier evaluación.

En una evaluación ya realizada, pide «Anota los escaneos sin recalificar». El [visor de corrección](docs/ANOTACIONES.md) permite revisar las marcas rojas por criterio, editar notas al margen y generar un PDF privado por examen.

Para explorar una corrección ya realizada, pide «Abre el [resumen de calificaciones](docs/RESUMEN.md) sin recalificar». Compara ejercicios, filtra la distribución y abre el detalle de cada nota.

## Qué incluye

Orientación contextual mediante «¿Qué puedo hacer ahora?». Puesta en marcha
con espacios configurables, selección de fuentes, catálogo e instrucciones en `AGENTS.md`; Mapa docente con índice, conceptos,
consultas trazables y grafo HTML, actividades y
enunciados, apuntes, evaluación de entregas con rúbricas, bancos
GIFT asociados a los materiales, modelos equilibrados combinando bancos,
GIFT ofuscado, notas de actividades y feedback priorizado para Moodle, redacción clara e
infografías didácticas. [Guía de uso](docs/USO.md) y
[catálogo de skills](docs/CATALOGO.md).

Las fuentes docentes y los datos del alumnado pertenecen al proyecto del
profesor, no a la instalación del plugin. Las tareas simples pueden partir de
una conversación; la [ficha reutilizable](templates/ficha-asignatura.json) permite
mantener contexto entre encargos. Los materiales escritos usan Markdown y PDF;
el Mapa docente conserva sus páginas navegables en Markdown estándar, un registro
JSON, un lector `index.html` y un grafo HTML autónomo. Consulta la [guía del Mapa docente](docs/MAPA-DOCENTE.md)
y su [índice de ejemplo](examples/mapa-docente/mapa-docente/index.md).

## Puesta en marcha del proyecto docente

Puedes empezar con tus carpetas de siempre. Por ejemplo, asigna «Temas» y «Laboratorio» al material de referencia, «Producción» al material generado y «Trabajos recibidos» a las entregas. El agente clasifica las unidades en el catálogo. Una práctica puede conservar juntos el guion, los datos y el cuaderno, aunque cada documento tenga una función distinta.

Para tus ideas de clase, posibles preguntas y notas de planificación, puedes pedir **«Añade un espacio para mis notas del curso»**. El agente puede reutilizar tu carpeta de borradores o crear `Notas del curso/`. Puedes editarla directamente. Queda fuera del mapa y de las vistas del alumnado. [Cómo incorporar una nota como referencia](docs/PROYECTO-DOCENTE.md#guardar-ideas-y-borradores-del-profesor).

Para reorganizar, pide una propuesta y elige qué movimientos aceptar. Para convertir un borrador de IA en referencia de la asignatura, pide que lo incorpore a la carpeta elegida. El catálogo conserva su procedencia. Los trabajos y calificaciones se usan en su proceso de evaluación y quedan fuera de la wiki.

[Guía de organización](docs/PROYECTO-DOCENTE.md) · [Curso de ejemplo](examples/curso-v4/README.md).

## Si cambias los materiales por tu cuenta

Puedes seguir editando, añadiendo o moviendo tus archivos como de costumbre.
Al retomar el trabajo con el curso en cada sesión, el agente comprueba qué ha
cambiado en las carpetas acordadas. Primero compara los datos de los archivos.
Si detecta cambios, te avisa y te explica qué está revisando. Si prevé que el
proceso llevará tiempo, te lo dice antes de empezar. Solo profundiza en las
fuentes necesarias. No tienes que programar tareas en cada equipo.

Prueba **«He actualizado el tema 3. ¿Qué prácticas y preguntas debo revisar?»**
El agente explica qué ha podido comprobar, qué páginas del mapa pueden estar
desactualizadas y qué decisiones te corresponden. La revisión conserva las
evaluaciones ya distribuidas y las calificaciones.
[Cómo funciona la revisión de coherencia](docs/COHERENCIA.md).

## Del material a la evaluación

Puedes empezar por **«¿Qué puedo hacer ahora con mi asignatura?»**. La ayuda
consulta los índices disponibles y propone siguientes pasos con sus entradas.

- **Actividades:** diálogo sobre conocimientos, fuentes y condiciones de IA;
  enunciado, plantillas pertinentes y rúbrica completa reservada al docente.
- **Cuestionarios:** preguntas vinculadas a materiales o actividades,
  reparto de contenidos y dificultad, modelos PDF y un único `moodle.gift` ofuscado. Impórtalo una sola vez con **Obtener categoría del archivo** y crea un cuestionario por modelo.
- **Corrección:** evidencias por criterio y actualización de una copia de la
  hoja de tarea o del libro de calificaciones, con identificadores explícitos.
- **Feedback de cuestionario:** hasta tres dificultades prioritarias y recomendaciones
  desde materiales del estudiante; conserva las notas calculadas por Moodle.

[Actividades](docs/ACTIVIDADES.md) · [Bancos](docs/BANCOS.md) ·
[Calificaciones](docs/CALIFICACIONES.md) · [Recorrido de ejemplo](examples/recorrido-docente/README.md).
Al terminar una actividad, el agente ofrece preparar su carpeta de recepción
con el mismo nombre en el espacio de entregas. Allí colocarás los trabajos en
`recibidos/entregas/` y el CSV original de Moodle en `recibidos/`. Al pedir la
corrección, consulta el enunciado y la rúbrica de la actividad y entrega una copia
con notas y feedback en `correccion/`. Cada lote incluye un LEEME con los pasos.
Para el [libro acumulativo](docs/CALIFICACIONES.md#libro-acumulativo), solo se usan las cabeceras del Excel junto con un listado independiente. El CSV del curso queda en `Correcciones/`, con una sola carpeta de resultados vigentes por actividad. Una nueva corrección parte de cero.

Para los cuestionarios puedes pedir **«Guíame paso a paso para preparar Moodle»** o **«Ayúdame a devolver los comentarios sin cambiar las notas»**. Tú realizas cada paso en Moodle. El asistente te indica qué seleccionar, qué resultado esperar y cómo comprobarlo antes de continuar. [Cómo preparar un cuestionario por modelo y comprobar su orden](docs/MOODLE.md#preparar-moodle-por-modelo).

También puedes pedir apuntes,
infografías y diapositivas visuales individuales. La skill de infografías trabaja en formato de imagen.

## Próximos pasos durante el trabajo

Al terminar una tarea, el agente propone próximos pasos con ejemplos de petición:

- **Inicio → mapa docente → elección del siguiente trabajo.** Si el mapa ya
  existe, propone consultarlo, visualizarlo o actualizarlo.
- **Actividad → evaluación de sus entregas.** Si aún no hay entregas, explica
  cuáles se necesitarán junto con la rúbrica y la hoja de calificaciones.
- **Banco → modelos impresos → feedback.** Para el último paso necesita el
  manifiesto del cuestionario y los resultados por pregunta, además de las notas.
- **Apoyos:** apuntes y diapositivas visuales individuales a partir de las fuentes.

Las sugerencias usan los registros y archivos pertinentes. Una carpeta vacía
no acredita un resultado; un indicio se verifica antes de proponer repetirlo.
Tú decides cuándo iniciar la siguiente tarea. Puedes combinarla con un estilo de redacción en la misma petición.
Por ejemplo, «Crea la wiki en español simplificado» o «Prepara la actividad y redacta las instrucciones para el alumnado en inglés técnico claro».
[Reglas de orientación](docs/FLUJOS-DOCENTES.md).

## Mapa docente

Una skill crea, actualiza y visualiza el mapa. Otra responde preguntas sobre su contenido en modo de solo lectura. Crear o actualizar el mapa escribe también en el `AGENTS.md` de
la raíz del proyecto docente la ruta a su índice y la regla común de consulta:
índice → enlaces pertinentes → originales cuando sean necesarios. El agente
reúne la evidencia del encargo sin volver a recorrer toda la documentación.
Esta integración conserva las reglas previas y no exige ejecutar antes la skill
de puesta en marcha. Si no se conoce la raíz del proyecto, se solicita.

El profesor elige las carpetas y las exclusiones del corpus. El catálogo distingue un cambio de ubicación de una nueva versión del contenido. Un traslado conserva las citas y permite reparar sus enlaces. Una modificación señala las páginas que el agente debe revisar. Los contenidos de IA se incorporan como referencias por decisión expresa. Las entregas y las calificaciones quedan fuera del mapa.

La wiki se guarda en el espacio de producción elegido para el curso. Dentro de él, `contenidos/` organiza
conceptos, presentaciones, apuntes, prácticas y talleres; `reservado/` separa
evaluaciones, soluciones y criterios que no deben trasladarse al alumnado.
La organización interna se adapta al contenido. El tipo de material y su acceso son clasificaciones
independientes.

Las páginas usan enlaces Markdown normales, sin dependencia de Notion, Obsidian
o frontmatter obligatorio. El registro `fuentes.json` documenta varias raíces
en `source_roots`, las fuentes y las páginas en `pages`. Las rutas son relativas
al mapa y a cada raíz. Si no se puede representar una ubicación con rutas
relativas, como entre unidades distintas en Windows, se comunica la limitación;
no se trasladan ni copian archivos automáticamente.

Crear o actualizar el mapa incluye regenerar el lector `index.html` y el grafo
tras validar las páginas y su correspondencia con el corpus vigente.
El lector abre el índice Markdown renderizado y permite navegar entre páginas,
buscar y consultar por separado los contenidos reservados. Ambos HTML funcionan
sin servidor. El grafo permite arrastrar, ampliar, buscar y filtrar nodos;
«Reorganizar» redistribuye solo los visibles, conservando filtros y selección.
Su panel ofrece documentos de la wiki renderizados, Markdown editables y originales;
los archivos originales deben seguir accesibles para abrirlos. Las evaluaciones aparecen diferenciadas y ocultas al
inicio mediante un filtro que no es un control de seguridad.

La vista opcional de estudiantes excluye de los datos los nodos no autorizados y
los que dependen de ellos, incluso de forma transitiva; no ofrece enlaces salientes
a archivos ni distribuye los documentos. Compartir el HTML docente con filtros
activados no equivale a esa exportación. El mapa no aplica autenticación ni se
publica automáticamente.

## Adaptar a tu materia

Elige disciplina, nivel, idioma, objetivos, fuentes, actividad y criterios de
evaluación para cada proyecto. Se admiten formación escolar, universitaria,
profesional y otros contextos; no se impone una rúbrica, matrícula institucional
ni escala sobre diez. Los ejemplos son sintéticos y no se heredan como reglas.
Puedes trabajar en español o en inglés. Si quieres un estilo concreto, pide
**español conciso** o **inglés técnico claro** para el texto que corresponda.
El estilo inglés adapta ideas de ASD-STE100 a la materia y al lector. Por defecto, esa elección se aplica solo al encargo actual. [Ejemplos de uso](docs/USO.md).

Puedes comenzar con la [ficha vacía](templates/ficha-asignatura-vacia.md) o con un
encargo en la conversación. Moodle solo es necesario para sus flujos de
intercambio; el mapa, las actividades, los apuntes y las rúbricas pueden usarse
sin él. [Alcance y revisión de generalidad](docs/GENERALIDAD.md).

## Instalación

Sigue la [guía para profesores, administradores y usuarios avanzados](docs/INSTALACION.md).
El repositorio incluye marketplaces para OpenAI y Claude. En OpenCode, conserva
la copia local completa para que las skills puedan acceder a sus referencias y
utilidades. [Configuración de OpenCode](docs/INSTALACION.md#opencode).

En [Descargas y novedades](https://github.com/cjescudero/asistente-docente/releases)
se ofrecen los paquetes Agent Plugins, Claude y código fuente, junto con sus
huellas de integridad. La guía avanzada explica cuándo descargar uno.

## Utilidades para agentes y desarrollo

Se necesita **Python** para las utilidades; la [guía avanzada](docs/INSTALACION.md#instalación-avanzada)
indica la versión mínima. No hay claves API ni
servidores que configurar. El agente puede preparar carpetas e instrucciones mediante herramientas de
archivos sin Python. Los comandos siguientes documentan las utilidades; no son
un requisito para pedir la puesta en marcha en lenguaje natural.

macOS/Linux, desde la carpeta del plugin:

```sh
python3 scripts/setup_environment.py
```

Windows PowerShell:

```powershell
py -3 scripts/setup_environment.py
```

La preparación normal usa la caché del usuario, fuera del plugin y del curso;
el instalador muestra la ruta del intérprete y cómo ejecutar el diagnóstico.
`--dev` conserva `.venv` para desarrollo. `doctor --project RUTA_CURSO` añade la
comprobación del proyecto; `doctor` sin esa opción mantiene el diagnóstico de
capacidades. Distingue `basic_ready` y `pdf_ready`; usa `doctor --pdf` para exigir
las capacidades PDF y `doctor --test-pdf` para probar la generación de un PDF temporal.

La instalación básica prepara Markdown y el lector de la wiki. Añade `--pdf`
para instalar Playwright y Chromium; `--dev` prepara validaciones y pruebas.
`--venv` permite preparar un entorno fuera del curso y de una instalación
de solo lectura; reutilizar el entorno del anfitrión cuando ya sea suficiente.
`--dry-run` muestra las operaciones. `sh install.sh` conserva el acceso rápido
en macOS/Linux y acepta las mismas opciones.

Si el anfitrión ya tiene Python y las dependencias, puede usarlos directamente.
Los bancos GIFT, el feedback, la validación del mapa y el grafo usan Python
estándar. Para PDF se puede indicar un navegador ya disponible mediante
`ASISTENTE_DOCENTE_CHROMIUM`; si no funciona, se conserva el HTML y se declara
el PDF pendiente. La generación de imágenes requiere esa capacidad del anfitrión.

## Ejemplo completo sin datos reales

Los comandos siguientes son ejemplos para agentes y desarrollo. Usan `.venv`
preparado con `--dev`; con la instalación normal, sustituir el intérprete por la
ruta indicada por el instalador. Guarda resultados **fuera del plugin**, por
ejemplo en una carpeta hermana llamada `demo-docente`:

```sh
.venv/bin/python scripts/docencia.py validate-bank examples/humanidades/banco.gift
.venv/bin/python scripts/docencia.py build-cuestionarios examples/humanidades/banco.gift --metadata examples/humanidades/metadatos.json --output ../demo-docente/cuestionario --title "Fuentes e interpretación histórica" --models 4 --questions 4 --seed 42
.venv/bin/python scripts/docencia.py build-feedback ../demo-docente/cuestionario/manifest.json --input examples/resultados-sinteticos.csv --config examples/feedback-config.json --output ../demo-docente/feedback
.venv/bin/python scripts/docencia.py render-markdown examples/apuntes.md --output ../demo-docente/apuntes
.venv/bin/python scripts/validate_library.py examples/mapa-docente/mapa-docente
```

El [ejemplo de Mapa docente](examples/mapa-docente/README.md) contiene siete
fuentes sintéticas en dos carpetas: cinco revisadas completas, una parcial y una
pendiente. Su [índice](examples/mapa-docente/mapa-docente/index.md) enlaza las
páginas, el [lector HTML](examples/mapa-docente/mapa-docente/index.html) y los grafos
`grafo-docente.html` y `grafo-estudiante.html`. Para mantener
un mapa propio, trabajar en la carpeta del curso y generar allí el HTML con
`scripts/build_graph.py`; véase [uso](docs/USO.md).

También hay un [banco de ciencias](examples/ciencias/banco.gift) con
[metadatos](examples/ciencias/metadatos.json). Todos los ejemplos son sintéticos.
La carpeta [demostración](examples/demostracion) incluye los nueve PDF revisados,
HTML, GIFT, manifiestos, snapshots y comentarios producidos en la validación.
Es material de referencia; genera los resultados de cada curso fuera del plugin.
El emparejamiento de humanidades queda expresamente excluido de los modelos;
la CLI comunica los identificadores excluidos.

`--html-only` permite generar y comprobar el modelo sin navegador. Si se pide
PDF y falla, los HTML y el manifiesto se conservan y la CLI devuelve código 2;
no declara éxito de PDF. Código 1 significa entrada o procesamiento inválidos.
No se sobrescriben resultados de cuestionarios ni comentarios existentes.

## Formatos y límites

- GIFT: opción única, múltiple, verdadero/falso, numérica y emparejamiento.
  Cuestionario impreso: los primeros cuatro tipos. Se exige título/ID único.
- Se rechazan respuesta corta, ensayo, Cloze, preguntas sin ID, texto después
  del bloque de respuestas, formatos por opción y sintaxis ambigua. No es un
  importador universal de todas las variantes Moodle.
- HTML: texto, listas, tablas y formato básico; `rowspan`/`colspan` conservados.
  El formato GIFT `moodle` conserva HTML básico y saltos de línea; no reproduce
  todos los filtros, autoenlaces y extensiones de un curso Moodle.
  HTML activo, SVG, MathML e imágenes incrustadas en enunciados requieren una
  adaptación explícita y se rechazan, sin perder contenido silenciosamente.
- Matemáticas: `\(...\)` y `\[...\]`, con MathJax local (base, ams y
  newcommand). Sin carga remota de extensiones. Escapar símbolos GIFT en el banco.
- Feedback: exportaciones UTF-8/UTF-8 BOM y separador coma, punto y coma o tabulador.
  Las columnas y los máximos son explícitos; no se presume escala sobre diez.
- Notebooks y Word se preparan con capacidades disponibles del anfitrión; no
  hay un corrector universal de código ni conversión a Word en esta CLI.
- Mapa docente: el agente lee y sintetiza fuentes con las capacidades disponibles.
  El validador comprueba inventario, rutas, enlaces y huellas; no ingiere PDF,
  ejecuta notebooks ni certifica la corrección semántica de una síntesis.
  El grafo deriva relaciones de enlaces Markdown reales, no de proximidad visual.
  El registro del mapa documenta las fuentes y páginas necesarias para lector y grafo.

[Contratos técnicos](docs/CONTRATOS.md) · [Guía Moodle](docs/MOODLE.md)

## Imágenes en Codex

Al iniciar el curso, el asistente comprueba si hay un generador de imágenes disponible. Si accedes con una clave de API, puede faltar el generador integrado. Con una cuenta de ChatGPT depende del plan, el modelo y la configuración. Consulta las [opciones para generar una ilustración](docs/INSTALACION.md#si-no-se-puede-generar-una-imagen). Nunca pegues la clave en el chat.

## Cómo citar el plugin

Para citar el proyecto en su conjunto, utiliza el DOI permanente de Zenodo.

> Escudero, C. J. (2026). *Asistente docente / Teaching Assistant* [Software]. Zenodo. [https://doi.org/10.5281/zenodo.23454378](https://doi.org/10.5281/zenodo.23454378)

**BibTeX del proyecto**

```bibtex
@misc{escudero2026asistente,
  author    = {Escudero, Carlos J.},
  title     = {{Asistente docente / Teaching Assistant}},
  year      = {2026},
  publisher = {Zenodo},
  note      = {Software},
  doi       = {10.5281/zenodo.23454378},
  url       = {https://doi.org/10.5281/zenodo.23454378}
}
```

## Desarrollo y distribución

```sh
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/sync_manifests.py --check
.venv/bin/python scripts/validate_plugin.py --public
.venv/bin/python scripts/build_release.py --source
```

Las pruebas PDF son optativas en la suite: establecer `RUN_PDF_TESTS=1` cuando
Chromium esté disponible. El pipeline incluido para GitHub comprueba el código
y construye paquetes como artefactos; no publica releases ni notas de alumnos.
Los ZIP excluyen entornos, cachés y datos operativos. `SHA256SUMS` permite
comprobar su integridad; `contents.json` registra el contenido común.

La subida del código no demuestra una instalación real en cada anfitrión.
La distribución se mantiene en los marketplaces de GitHub; no se solicita
publicación en los directorios públicos de OpenAI ni de Anthropic.
El contenido propio está bajo MIT por decisión del propietario. MathJax y el
esquema Agent Plugins conservan sus avisos Apache-2.0. Consulta cómo
[contribuir](CONTRIBUTING.md) y [preparar la publicación en GitHub](docs/PUBLICACION-GITHUB.md).
Los paquetes se distribuyen en [GitHub Releases](https://github.com/cjescudero/asistente-docente/releases).

[Procedencia](docs/PROCEDENCIA.md) · [Avisos](NOTICE.md) ·
[Validación realizada](docs/VALIDACION.md)
