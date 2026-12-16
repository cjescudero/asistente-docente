# Instalación de Asistente docente

Asistente docente se distribuye desde un repositorio público. Para ChatGPT, Codex
y Claude se añade el marketplace de GitHub a la aplicación o al espacio de
trabajo y después se instala el plugin. OpenCode 2.x carga las skills desde una
copia local del proyecto. [Repositorio en GitHub](https://github.com/cjescudero/asistente-docente).

- [Instalación para profesores](#instalación-para-profesores): sin terminal.
- [Instalación para administradores](#instalación-para-administradores): permisos y actualizaciones.
- [Instalación avanzada](#instalación-avanzada): Codex CLI, Claude Code, OpenCode y Python.

Consulta las [publicaciones en GitHub](https://github.com/cjescudero/asistente-docente/releases) para conocer los cambios disponibles. Después de actualizar el marketplace, comprueba la versión instalada. Si está fijada a una revisión concreta, el administrador puede cambiarla para recibir las novedades.

## Instalación para profesores

### Elegir la vía adecuada

| Situación | Qué hacer |
| --- | --- |
| ChatGPT de tu organización | Pedir al administrador que incorpore el marketplace; después instalar el plugin desde los plugins de ese espacio de trabajo. |
| Claude con plugins disponibles | Añadir el marketplace desde Personalizar y después instalar Asistente docente. |
| Codex o Claude Code | Instala el plugin desde el marketplace del repositorio. Sigue los pasos de [Codex CLI](#codex-cli) o [Claude Code](#claude-code). |
| OpenCode 2.x | Descarga el paquete fuente y configura la ruta a `skills/`. Sigue los pasos de [OpenCode](#opencode). |
| ChatGPT individual, sin espacio administrado | Consultar la alternativa con [Codex CLI](#codex-cli); no se presupone una importación gráfica para cualquier cuenta. |

Los pasos con los nombres de menús están en el
[Inicio rápido del README](../README.md#inicio-rápido).
No necesitas descargar ZIP, clonar el repositorio ni preparar Python para seguir
ese recorrido. En Claude necesitas un plan con plugins; las políticas de tu
organización también pueden limitar las fuentes admitidas.
[Disponibilidad y menús de Claude](https://support.claude.com/en/articles/13837440-use-plugins-in-claude).

### Si no aparece el plugin

En ChatGPT, comprueba que estás en el espacio de trabajo donde se importó el
marketplace y que su responsable lo habilitó para tu perfil. Facilítale el
[enlace del repositorio](https://github.com/cjescudero/asistente-docente) y la
[sección para administradores](#instalación-para-administradores).

En Claude, confirma que añadiste el repositorio y que estás viendo sus plugins.
Puede aparecer con el identificador `asistente-docente`. Si la organización
bloquea ese marketplace, solicita su autorización al responsable. No hace falta
buscar el plugin entre los publicados por OpenAI o Anthropic.

### Empezar con un curso

Tras la instalación, abre una conversación en ChatGPT Work o Claude Cowork,
o inicia Codex, Claude Code u OpenCode en la carpeta del curso.
Selecciona una carpeta para tu curso y concede al agente acceso a ella. Puede
ser una carpeta local sincronizada con OneDrive o SharePoint, con los archivos
disponibles localmente. Instalar el plugin no concede ese acceso ni configura
la sincronización.

Pide **«Inicia mi proyecto docente»**. Puedes añadir la materia y el nivel, si
los conoces. El asistente sigue estos pasos.

- Pregunta solo por el contexto, las carpetas, los tipos de material y las
  exclusiones que falten; permite dejar la selección pendiente.
- Si ya tienes materiales, te ofrece [organizarlos por contenido, moverlos juntos sin reorganizarlos o dejarlos en su sitio](PROYECTO-DOCENTE.md#elegir-cómo-organizar-las-carpetas). Si empiezas sin materiales, puedes aportarlos después en el chat, por separado o en un ZIP, o guardarlos en la carpeta del curso.
- Puedes elegir la estructura de carpetas en español o en inglés independientemente del idioma de conversación y del de los materiales.
- Conserva las instrucciones del profesor en `AGENTS.md`, consulta los conflictos y pide aprobación antes de trasladar originales.
- [Revisa las herramientas disponibles](#comprobación-de-herramientas-al-iniciar) antes de escribir en la carpeta. Si el curso necesita un catálogo o una selección persistente, prepara **Gestión del proyecto**.
- Recomienda crear el mapa. Puedes encargarlo cuando hayas elegido las carpetas que le servirán de fuente.

Comprueba que el agente ha leído `AGENTS.md`; si su aplicación no lo carga,
pídele que lo lea al comenzar. El plugin no genera `CLAUDE.md` por sistema.
Una petición sencilla con texto o adjuntos suficientes puede resolverse sin wiki
ni proyecto completo. Véanse el [contrato del curso](PROYECTO-DOCENTE.md), el
[ejemplo sintético](../examples/curso-v4/README.md).

### Si no se puede generar una imagen

El estilo manuscrito funciona con distintos generadores. Puedes pedir «Comprueba si puedes crear una imagen aquí. Si no puedes, dame el diseño y el texto para usarlo en otro generador».

1. Comprueba qué herramienta de **generación** ofrece esta sesión. El diagnóstico local de Python o PDF no demuestra que puedas crear ilustraciones. Si no hay herramienta, di «En esta sesión no veo un generador de imágenes disponible». Si la hay pero falla, distingue ese fallo de la ausencia de herramienta.
2. Si utilizas Codex, abre el [menú de perfil](https://developers.openai.com/codex/auth) para identificar cómo entraste. Basta con distinguir estas dos situaciones.

   | Acceso a Codex | Cómo proceder |
   | --- | --- |
   | **Cuenta de ChatGPT** | Usa el generador integrado si está disponible. Depende del plan, del modelo, del proveedor y de la configuración. Si falta, comprueba con el administrador qué permite la cuenta. |
   | **Clave de API (API key)** | En la configuración estándar de Codex puede faltar el generador integrado. Puedes seguir preparando el curso. Para ilustrar, usa una cuenta de ChatGPT compatible si tu organización lo permite, solicita la vía API independiente o lleva el prompt a otro generador. |

   Si cambias de cuenta, hazlo tú desde el perfil y comprueba la herramienta en una sesión nueva. Si tu institución exige una clave, conserva el acceso autorizado. El agente no debe cerrar sesiones ni cambiar cuentas por su cuenta. Si desconoces el método, basta con comprobar las herramientas disponibles. Este diagnóstico vale también en macOS y Linux.

   La [implementación de Codex consultada](https://github.com/openai/codex/blob/5158940af5b2ca4289ee7b273f1b3daeb320aa8f/codex-rs/core/src/tools/spec_plan.rs#L1086-L1121) distingue [los modos de acceso](https://github.com/openai/codex/blob/5158940af5b2ca4289ee7b273f1b3daeb320aa8f/codex-rs/protocol/src/auth.rs#L54-L63). Comprueba siempre la sesión real. Para la [API de imágenes](https://developers.openai.com/api/docs/guides/image-generation) hace falta un cliente autorizado, permisos y facturación de API. La suscripción de ChatGPT y el acceso de Codex con clave no garantizan ese acceso independiente. No extraigas credenciales de la aplicación.

3. Si se está considerando un cliente externo que usa `OPENAI_API_KEY`, comprueba solo su presencia en el entorno que lo ejecutaría. En Windows, desde PowerShell, `-not [string]::IsNullOrWhiteSpace($env:OPENAI_API_KEY)` devuelve verdadero o falso sin mostrar el secreto. Un resultado negativo solo describe ese proceso. Si el profesor acaba de configurar la variable, vuelve a abrir la aplicación correspondiente y comprueba de nuevo. Nunca pidas que pegue la clave, ni la guardes en el curso, el registro o una captura.
4. Si el profesor quiere usar una API externa y el entorno lo permite, explica qué texto saldrá del equipo y el posible coste. Espera su aprobación. Usa un prompt sin datos personales. Comprueba una imagen antes de generar más. Si hay un error, revisa el mensaje depurado para distinguir autenticación, permisos del proyecto, límites de uso o conexión. No repitas solicitudes de pago a ciegas.
5. Si la vía no está disponible o se descarta, entrega el diseño y el prompt reutilizable con el texto literal y marca la ilustración como pendiente. El profesor puede usar otro generador y traer la imagen para revisarla. Acuerda cualquier sustitución por una lámina maquetada.

### Comprobación de herramientas al iniciar

El asistente comprueba qué puede hacer con tu curso. Por ejemplo, «Puedo organizar tus carpetas y preparar cuestionarios. Para imprimirlos en PDF falta Chromium. ¿Quieres que lo instale en tu equipo? También podemos seguir con HTML y dejar la impresión para después».

Si el asistente puede instalar la herramienta, te explica qué descargará y dónde la guardará. Con tu permiso, realiza la instalación y comprueba el resultado. Si no puede, te indica un paso cada vez y espera a que le digas qué aparece en pantalla. No necesitas conocer comandos para empezar.

**¿Dónde falta la herramienta?** Si trabajas en un entorno remoto, instalar programas en tu ordenador puede no cambiar lo que el asistente puede hacer. Antes de instalar, el asistente distingue ambos entornos. Si no puede comprobar el tuyo, te pregunta qué sistema utilizas solo cuando necesita guiarte. En un equipo gestionado puede preparar una petición para el personal técnico.

**¿Qué puedo aplazar?** Con acceso de escritura puedes preparar las carpetas y las instrucciones sin Python. Para el catálogo y las herramientas de cuestionarios se necesita Python. Las demás necesidades dependen de lo que quieras hacer. Por ejemplo, leer un PDF existente y generar uno nuevo requieren capacidades distintas. Puedes pedir «Vuelve a comprobar mis herramientas» sin cambiar el proyecto.

[Pasos de instalación según el sistema operativo](#preparar-las-herramientas-según-el-sistema-operativo).

## Instalación para administradores

### ChatGPT: incorporación al espacio de trabajo

Utiliza el recorrido de [instalación en ChatGPT del README](../README.md#instalación-en-chatgpt)
con una cuenta administradora y selecciona el espacio de trabajo correcto.
El repositorio es `https://github.com/cjescudero/asistente-docente`; el campo
**Ruta debe quedar vacío**, porque los catálogos están en la raíz del repositorio.
No introduzcas la ruta de un archivo JSON ni una URL de carpeta de GitHub.

La cuenta GitHub autorizada para importar debe poder leer el repositorio y
mantener ese acceso. Revisa el resultado de importación y establece la política
de instalación para los roles docentes: **Disponible** si cada profesor lo
instala, o **Instalado** cuando corresponda a la política de la organización.
Los valores del catálogo no sustituyen esta configuración del espacio de trabajo.
Asistente docente no incluye conectores ni exige conectar cuentas de Moodle.
[Importación y permisos oficiales](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github).

Puedes dejar vacía la referencia de rama para seguir la rama predeterminada,
o fijar una revisión aprobada. Las actualizaciones del repositorio pueden
incorporarse mediante la sincronización diaria. Para solicitarlas manualmente,
abre **Plugins → Marketplaces**, selecciona el catálogo y pulsa **Sync now**.
Revisa el informe y la versión resultante antes de anunciar la actualización.
[Gestión de marketplaces](https://learn.chatgpt.com/docs/enterprise/plugin-management).

### Claude: permisos de la organización

La vía del README añade directamente el marketplace público de este proyecto
por la interfaz de Claude. Un responsable con rol Owner o Primary Owner puede
limitar los repositorios permitidos; debe permitir esta fuente si el profesorado
va a añadirla. Las listas se gestionan en los ajustes administrados de
**Organization settings → Claude Code** y también afectan a Claude y Cowork.

No confundir esa vía con la sincronización central de un repositorio de la
organización. Según la documentación actual, **Sync from GitHub** para
marketplaces organizativos admite repositorios privados o internos, no este
repositorio público directamente. Si la institución elige esa vía, debe mantener
una copia privada o interna aprobada, conservar el catálogo y gestionar sus
actualizaciones desde el origen público.

Para esa copia, el recorrido es **Organization settings → Plugins & skills →
Marketplaces → Add plugins → Sync from GitHub**. Conecta el repositorio de la
institución y define el acceso de los miembros. Las actualizaciones de la copia
se sincronizan desde esa sección con **Update** o según su configuración
automática. Esta es una opción de administración, no un paso que deba realizar
cada profesor. [Gestión oficial de plugins en organizaciones Claude](https://support.claude.com/en/articles/13837433-manage-plugins-for-your-organization).

### Qué contiene el repositorio

| Archivo | Función |
| --- | --- |
| `.agents/plugins/marketplace.json` | Catálogo para OpenAI/Codex; apunta al plugin en la raíz. |
| `.claude-plugin/marketplace.json` | Catálogo para Claude; apunta al mismo contenido. |
| `plugin.json` | Identidad, versión y presentación comunes en Agent Plugins 1.0. |
| `.codex-plugin/plugin.json` y `.claude-plugin/plugin.json` | Adaptadores generados para sus clientes. |

Añadir estos catálogos no publica el plugin en ningún directorio público ni lo
habilita en todas las cuentas. Publicar una release en GitHub tampoco lo instala
en las aplicaciones. Los ZIP de plugin no incluyen marketplaces: para esta vía
se utiliza el repositorio completo. El ZIP `*-source.zip` sí conserva los
catálogos. Los formatos admitidos se documentan en
[OpenAI](https://learn.chatgpt.com/docs/enterprise/plugin-management) y
[Claude Code](https://code.claude.com/docs/en/plugin-marketplaces).

## Instalación avanzada

Estos procedimientos son para personas que usan terminal o prestan soporte.
No son requisitos para el recorrido gráfico del profesorado.

### Codex CLI

También puedes usar Codex como entorno habitual para trabajar en la carpeta del curso.
Necesitas Codex CLI con soporte de marketplaces y acceso a GitHub. Comprueba
que `codex plugin marketplace --help` esté disponible y registra el origen:

```sh
codex plugin marketplace add https://github.com/cjescudero/asistente-docente.git
codex plugin marketplace list
```

Esto registra el catálogo; después inicia `codex` y escribe `/plugins` dentro
de su sesión. Elige el marketplace `asistente-docente` e instala el plugin.
Abre una sesión nueva sobre la carpeta del curso para cargar sus skills.
La [gestión de fuentes de Codex](https://developers.openai.com/plugins/build/plugins)
y el [navegador de plugins de la CLI](https://learn.chatgpt.com/docs/plugins#plugin-browser-in-codex-cli)
describen ambos pasos. Si el comando no existe, actualiza Codex según su guía;
no se sustituye por una supuesta importación gráfica en cualquier cuenta web.

Para refrescar el origen configurado, usa
`codex plugin marketplace upgrade asistente-docente` y revisa la actualización
del plugin en `/plugins`. Esta instalación es para el entorno Codex: no incorpora
el marketplace a un espacio de trabajo administrado de ChatGPT.

### Claude Code

En una sesión de Claude Code, añade el marketplace e instala su plugin:

```text
/plugin marketplace add cjescudero/asistente-docente
/plugin install asistente-docente@asistente-docente
```

Inicia una sesión nueva en la carpeta del curso. Para revisar actualizaciones,
abre `/plugin`, selecciona el marketplace en **Marketplaces** y su acción de
actualización. No asumas que un marketplace externo tenga actualizaciones
automáticas activadas. [Instalación y gestión en Claude Code](https://code.claude.com/docs/en/discover-plugins).

### OpenCode

1. Descarga y descomprime el ZIP `*-source.zip`, o clona el repositorio. Guarda
   la copia completa fuera de la carpeta del curso para conservar las referencias
   a la documentación, las plantillas y los scripts. [Descargas en GitHub](https://github.com/cjescudero/asistente-docente/releases).
2. Ejecuta `opencode --version` para confirmar que utilizas OpenCode 2.x. En la raíz
   del curso, crea `opencode.json` o añade la entrada al archivo `opencode.json`
   o `opencode.jsonc` que ya uses. Conserva los demás ajustes y las rutas de
   skills que ya tengas.
3. Sustituye `/ruta/asistente-docente/skills` por la ruta absoluta a la carpeta
   `skills/` de tu copia. En Windows puedes escribir la ruta con barras
   inclinadas, por ejemplo `C:/Herramientas/asistente-docente/skills`.

**OpenCode 2.x** usa una lista directamente en `skills`.

```json
{
  "skills": ["/ruta/asistente-docente/skills"]
}
```

Abre una sesión nueva de OpenCode en la carpeta del curso. Si OpenCode te pide
permiso para leer archivos externos, revisa que la ruta solicitada pertenezca
a tu copia de Asistente docente. La ruta de skills carga la colección y el
agente consulta sus archivos de apoyo a medida que los necesita.
[Configuración de skills en OpenCode 2.x](https://opencode.ai/docs/skills/).

#### Probar el primer uso en OpenCode

Copia el contenido de `originales/` del curso de ejemplo a una carpeta nueva
y configura OpenCode ahí. [Curso de ejemplo](../examples/curso-v4/README.md).

Abre una sesión en esa carpeta y pide lo siguiente.

> Inicia mi proyecto docente. Usa «Unidad 1» como material de la asignatura y
> fuente para la wiki, «Producción» para los materiales nuevos y «Trabajos
> recibidos» para las entregas. Aplica esta organización y conserva los
> originales en su sitio.

Si el agente pide más instrucciones, puedes indicarle **«Usa la skill
`proyecto-docente-inicializacion-adaptacion` y la asignación de `espacios.json`
del ejemplo `curso-v4`»**. El ejemplo incluye el comando de inicialización para
reproducir la prueba desde la terminal.

Comprueba que `AGENTS.md` recoge los espacios, que existe
`Gestión del proyecto/proyecto-docente.json` con «Unidad 1» seleccionada y que
el guion y las mediciones siguen en su carpeta. El agente puede proponer crear
el mapa como próximo paso. Encárgaselo cuando quieras iniciar ese trabajo.
[Qué prepara la inicialización](#empezar-con-un-curso).

### Código fuente y copias locales

Para desarrollar, revisar o preparar utilidades fuera del anfitrión:

```sh
git clone https://github.com/cjescudero/asistente-docente.git
cd asistente-docente
```

Conserva toda la carpeta: las skills comparten documentación, recursos y scripts.
No basta con copiar un `SKILL.md`. Mantén la instalación separada de los cursos.
Para registrar una copia local, usa `codex plugin marketplace add ./asistente-docente`
o, dentro de Claude Code, `/plugin marketplace add ./asistente-docente`, desde
la carpeta que contiene esa copia. El paso posterior de instalación sigue siendo
necesario. No edites las cachés internas de las aplicaciones.

### Dependencias Python

Crear carpetas, configuración e instrucciones puede hacerse con las herramientas
de archivos del agente, sin Python. Las utilidades que lo usan necesitan
**Python 3.10 o posterior**; su instalación es independiente de instalar el plugin.

| Capacidad | Requisito adicional |
| --- | --- |
| Catálogo, GIFT, feedback CSV, validación estructural y grafo | Biblioteca estándar de Python |
| Lector, comprobación de secciones y navegación del mapa y conversión Markdown | `markdown-it-py` de `requirements.txt` |
| Lectura de XLSX en el libro de calificaciones | `openpyxl` de `requirements.txt` |
| Fórmulas en documentos generados | MathJax incluido en el plugin. Si falta, recuperar el paquete completo |
| PDF | `requirements-pdf.txt` y un navegador compatible |
| Imágenes y lectura de originales PDF o diapositivas | Herramientas disponibles en el anfitrión |

Reutiliza el entorno disponible si es suficiente. Para preparar otro, desde la
carpeta del plugin, usa `python3 scripts/setup_environment.py` en macOS/Linux o
`py -3 scripts/setup_environment.py` en Windows. El instalador muestra el
intérprete y cómo ejecutar el diagnóstico; guarda el entorno en la caché del
usuario, fuera del curso y del plugin.

Opciones: `--pdf` añade Playwright y Chromium; `--dev` prepara las dependencias de
desarrollo en `.venv`; `--venv RUTA` elige un destino externo; `--dry-run` muestra
las operaciones sin ejecutarlas. Una instalación de solo lectura requiere un
entorno externo. En Linux, consulta los
[requisitos de sistema de Playwright](https://playwright.dev/python/docs/browsers#install-system-dependencies)
si el navegador no arranca.

Con ese intérprete, `scripts/docencia.py doctor` comprueba capacidades y
`doctor --project RUTA_CURSO` añade el diagnóstico del curso. `basic_ready` y
`pdf_ready` son estados distintos; `doctor --pdf` exige las capacidades PDF.
`ASISTENTE_DOCENTE_CHROMIUM` permite indicar un navegador existente. Si falta
PDF, se conservan los archivos editables y HTML y se comunica el resultado pendiente.

### Preparar las herramientas según el sistema operativo

**Diagnóstico sin cambios.** Identificar primero el entorno de ejecución, los permisos de archivos y las funciones nativas para leer documentos, interpretar imágenes y producir entregables. Revisar los formatos por nombre y extensión, sin enviar originales a servicios externos. La presencia de una extensión no implica que se pueda extraer el contenido. Si no hay terminal, usar las capacidades declaradas por el anfitrión. Si no se puede verificar una función, comunicarlo sin afirmar que está ausente.

Sin Python, en una terminal local permitida se pueden localizar programas sin ejecutarlos. En Windows usar `Get-Command py,python,soffice,pdftotext,pdftoppm,tesseract,pandoc -CommandType Application -ErrorAction SilentlyContinue` en PowerShell. En macOS o Linux usar `command -v python3 soffice libreoffice pdftotext pdftoppm tesseract pandoc` y comprobar individualmente los resultados. No lanzar un Python de Windows desconocido para probarlo ni ejecutar herramientas de las carpetas del curso. En Windows, seguir la [guía de recuperación](#si-python-falla-al-iniciar-en-windows) si no hay un intérprete verificado.

Con un intérprete de confianza, reutilizar un entorno funcional, incluido el creado antes en la caché del usuario. Ejecutar `scripts/docencia.py doctor` desde la raíz del plugin con ese intérprete. Contrastar el sistema detectado con el equipo de destino. El informe separa Markdown, Excel, MathJax, Playwright y Chromium. Un código 2 indica capacidades incompletas. Leer el JSON, los errores y los indicadores individuales. Si la salida está vacía o no es válida, el diagnóstico queda pendiente.

- Los campos `optional_commands_found` y `optional_modules_found` indican alternativas detectadas. Para PDF con texto pueden servir Poppler o pypdf. Para escaneos, comprobar visión u OCR y el idioma necesario. Para Word y diapositivas, comprobar lectura nativa, LibreOffice o bibliotecas específicas. No exigir todas las alternativas ni confundir una biblioteca de lectura con la revisión de imágenes y gráficos. La generación de imágenes depende del anfitrión.
- `setup_modules_found` orienta sobre `venv`, `ensurepip` y `pip`. Un entorno ya preparado puede funcionar sin herramientas de instalación. Cuando se requiera PDF, ejecutar `doctor --test-pdf` si la política del entorno permite arrancar el motor local. Genera un documento temporal con una fórmula, sin abrir el curso ni acceder a Moodle. Solo `pdf_test: passed` acredita esa prueba. Si Chromium está instalado pero falla, revisar permisos, entorno y dependencias antes de reinstalar.
- Comunicar los resultados por tarea. Si la aplicación no permite instalar, no hay red o existe una restricción institucional, explicar el límite y guiar al profesor en el equipo adecuado. Instalar paquetes locales no otorga al anfitrión permisos ni capacidades remotas.

**Instalación asistida.** Proponer el cambio mínimo según el diagnóstico. Pedir autorización para los componentes, el destino y el alcance concretos. Si el agente puede hacerlo, ejecutar los pasos autorizados. En caso contrario, explicar solo el siguiente paso aplicable, esperar el resultado y adaptar la guía. No pedir contraseñas ni modificar el Python del sistema. Con privilegios restringidos, indicar al administrador el componente y la operación bloqueada.

1. Si falta Python, elegir la vía local correspondiente.
   - **Windows.** Usar el [gestor oficial de Python](https://docs.python.org/3/using/windows.html) de Microsoft Store o python.org. Tras instalar el gestor, seleccionar una versión de Python compatible, por ejemplo con `py install 3.12` en PowerShell. Este comando requiere el gestor actual. Abrir una terminal nueva y comprobar la versión y ruta del intérprete recién instalado.
   - **macOS.** Usar el [instalador oficial de Python para macOS](https://docs.python.org/3/using/mac.html). Abrir el paquete `.pkg`, seguir el asistente y completar la instalación de certificados de esa distribución. Abrir Terminal y comprobar `python3 --version`.
   - **Linux.** Identificar la distribución en `/etc/os-release`. Usar su gestor de paquetes. En [Ubuntu](https://documentation.ubuntu.com/ubuntu-for-developers/howto/python-setup/) el paquete `python3-full` incluye el soporte de entornos virtuales. Si hace falta, el administrador puede instalarlo con `sudo apt install python3-full`. Comprobar `python3 --version` y que sea al menos 3.10. En otras distribuciones consultar su guía oficial antes de indicar paquetes.
2. Si faltan el lector o Excel, usar el instalador del plugin descrito arriba. Para PDF añadir `--pdf`. Mostrar primero el plan con `--dry-run` y las mismas opciones. Tras la aprobación, ejecutar sin `--dry-run` usando el intérprete verificado y rutas absolutas entre comillas si hay espacios. No instalar `--dev` para un curso. Si solo falta el navegador de Playwright, usar el intérprete del entorno con `-m playwright install chromium`. En Linux, si faltan bibliotecas del sistema, consultar los [requisitos de Playwright](https://playwright.dev/python/docs/browsers#install-system-dependencies) y acordar el cambio por separado.
3. Para otros formatos sin lector disponible, identificar una única herramienta compatible y comprobar su procedencia y las instrucciones oficiales de ese sistema antes de proponerla. El instalador del plugin no instala Poppler, OCR ni suites ofimáticas. Si no es posible instalarlos, ofrecer una alternativa concreta, como exportar las diapositivas a PDF si el anfitrión puede leerlo.
4. Repetir el diagnóstico con el intérprete de destino indicado por el instalador. Para lectores externos, comprobar una muestra sintética del formato correspondiente. Reabrir el anfitrión si no detecta los cambios y verificar de nuevo. Si falla, comunicar el error y continuar únicamente con las funciones disponibles.

### Si Python falla al iniciar en Windows

Si Windows muestra «No se encontró `python313.dll`», el ejecutable que intentó arrancar necesita una instalación de Python 3.13 que no puede cargar. Puede tratarse de una instalación incompleta o de un entorno virtual copiado desde otro equipo. El aviso por sí solo no indica qué ruta se usó.

- **Para iniciar el curso ahora**, pide «Inicia mi proyecto docente usando solo las herramientas de archivos». Con acceso de escritura a la carpeta, el asistente puede acordar y crear la estructura e instrucciones y guardar la configuración. [Preparación mediante archivos](PORTABLE.md#iniciar-con-herramientas-de-archivos).
- **Para usar las utilidades**, instala Python 3.10 o posterior desde la distribución oficial o repara tu instalación existente. Después abre una nueva ventana de PowerShell y comprueba el intérprete con el comando de abajo. Debe mostrar una versión y una ruta. Si funciona en PowerShell, vuelve a abrir el anfitrión del plugin y usa ese intérprete. Si PowerShell funciona pero el anfitrión sigue mostrando el aviso, compara la ruta del ejecutable en ambos entornos. [Python en Windows](https://docs.python.org/3/using/windows.html).

```powershell
py -3 -c "import sys; print(sys.version); print(sys.executable)"
```

Si el entorno virtual del plugin se copió o quedó vinculado a una instalación anterior, crea uno nuevo a partir del Python que acabas de verificar. Usa `py -3 scripts/setup_environment.py --venv RUTA_NUEVA` desde la carpeta del plugin y elige una ruta fuera del curso. Instalar la distribución completa recupera el ejecutable y sus bibliotecas correspondientes. [Entornos virtuales de Python](https://docs.python.org/3/library/venv.html).

## Comprobación y mantenimiento

Verifica la versión instalada y prueba primero con el
[curso sintético](../examples/curso-v4/README.md). Las actualizaciones del
plugin no migran automáticamente los materiales ni las instrucciones del curso.
Desinstalarlo no elimina esos archivos, que viven fuera de su instalación.

Si ya tenías un curso, puedes pedir **«Revisa las instrucciones de mi proyecto
para incorporar la comprobación de coherencia y conserva mis reglas»**. El
agente te consultará si encuentra conflictos. Para probarlo, cambia un dato en
una fuente del curso sintético y pregunta en una sesión nueva qué materiales
dependen de ese dato. La [revisión de coherencia](COHERENCIA.md) se realiza
durante el uso del proyecto. No necesitas instalar un servicio de vigilancia
ni configurar tareas en cada equipo.

La documentación de los procedimientos se contrastó el **20 de octubre de 2026**
con las fuentes oficiales enlazadas. Esa revisión y la validación de manifiestos
no acreditan una instalación real en una cuenta de ChatGPT o Claude. Registra
por separado las pruebas de interfaz, permisos y carga de `AGENTS.md` siguiendo
[Compatibilidad](COMPATIBILIDAD.md). La carga de instrucciones depende de la
[versión y configuración de Claude Code](https://code.claude.com/docs/en/memory)
y del [recorrido de carpeta de Cowork](https://support.claude.com/en/articles/13345190-get-started-with-claude-cowork).
