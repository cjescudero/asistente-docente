"""Preparación portable de cursos y selección explícita de sus fuentes.

Las exclusiones son rutas exactas de archivos o árboles de directorios, nunca
patrones glob. Estas utilidades no crean una wiki ni leen contenido docente.
"""
from __future__ import annotations

import copy
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath, PureWindowsPath

from .project_text import diagnostic
from .language_context import use_language, with_diagnostics

CONFIG_NAME = "proyecto-docente.json"
INTERNAL_PROJECT_DIR = "_datos_internos_proyecto"
INTERNAL_MATERIAL_DIR = "_datos_internos"
CONFIG_V3 = f"{INTERNAL_PROJECT_DIR}/{CONFIG_NAME}"
MANAGEMENT_DIR = "Archivos de gestión del proyecto"
ENGLISH_MANAGEMENT_DIR = "Project management files"
MANAGEMENT_NAMES = (MANAGEMENT_DIR, "Gestión del proyecto", ENGLISH_MANAGEMENT_DIR,
                    "gestion-del-proyecto", "project-management")
CONFIG_V4 = f"{MANAGEMENT_DIR}/{CONFIG_NAME}"
COURSE_MARKER = "<!-- asistente-docente:curso-v4 -->"
DEFAULT_SPACES = {"sources": ["Material de la asignatura"], "generated": ["Material generado por IA"],
                  "submissions": ["Entregas"]}
ENGLISH_SPACES = {"sources": ["Course materials"], "generated": ["AI-generated materials"],
                  "submissions": ["Student submissions"]}
DEFAULT_NOTES_DIR = "Notas del curso"
IGNORED_FILENAMES = {".gitkeep", ".DS_Store"}
PLUGIN_ROOT = Path(__file__).resolve().parents[1]
START_MARKER = "<!-- asistente-docente:proyecto:inicio -->"
END_MARKER = "<!-- asistente-docente:proyecto:fin -->"
PROJECT_DIRECTORIES_V3 = (
    "fuentes/teoria", "fuentes/actividades", "fuentes/evaluaciones/cuestionarios",
    "fuentes/evaluaciones/bancos", "materiales_generados/materiales",
    "materiales_generados/actividades", "materiales_generados/bancos",
    "materiales_generados/cuestionarios", "mapa-docente", "resultados", "archivo",
    INTERNAL_PROJECT_DIR,
)
QUESTIONNAIRE_PATHS_V3 = {"sources": "fuentes/evaluaciones/cuestionarios",
                          "created": "materiales_generados/cuestionarios"}
PERMANENT_EXCLUSIONS = ("resultados", "mapa-docente", INTERNAL_PROJECT_DIR)
MATERIAL_RECORD_NAME = "material-docente.json"
MATERIAL_TYPES = frozenset({"material", "actividad", "banco", "cuestionario", "apuntes",
                            "diapositivas", "infografia"})
MATERIAL_STATUSES = frozenset({"borrador", "revisado", "listo-para-entregar"})
CORPUS_MATERIAL_STATUSES = frozenset({"revisado", "listo-para-entregar"})
PLUGIN_PREFERENCE = {
    "es": ("En Codex, dar preferencia a la versión instalada y habilitada de `asistente-docente`. "
           "Si hay habilidades homónimas, usar la de la copia activa con sus propios scripts y referencias."),
    "en": ("In Codex, prefer the installed and enabled version of `asistente-docente`. "
           "When skills share a name, use the active copy’s skill with its own scripts and references."),
}
PLUGIN_OVERRIDE = {
    "es": ("Respetar la selección del anfitrión. Si el docente pide expresamente probar otra copia y el anfitrión lo permite, "
           "usar esa copia para la prueba sin mezclar versiones."),
    "en": ("Respect the host’s selection. If the teacher explicitly requests a test of another copy and the host allows it, "
           "use that copy for the test without mixing versions."),
}
_MANUAL_PREFERENCE = (
    "En este curso, dar preferencia a la versión de `asistente-docente` instalada y habilitada en Codex. "
    "Si una habilidad también está disponible en una copia de desarrollo, usar la del plugin activo "
    "con sus propios scripts y referencias."
)


def plugin_rule(language):
    return PLUGIN_PREFERENCE[language] + " " + PLUGIN_OVERRIDE[language]


AGENTS_BLOCK_V3 = """<!-- asistente-docente:proyecto:inicio -->
## Proyecto docente

- Invocar `proyecto-docente-revision-coherencia` al primer uso del curso en cada sesión y antes de reutilizar materiales. Verificar manualmente solo las entradas necesarias y la versión de la convocatoria. Avisar siempre de los cambios y de qué se está comprobando. Advertir antes de una posible demora. Mantener las consultas en solo lectura y pedir permiso para actualizar la wiki.
- Consultar `_datos_internos_proyecto/proyecto-docente.json` para conocer la estructura, las fuentes
  elegidas y sus exclusiones. La selección no declara documentos leídos ni
  autoriza su publicación. No ampliar las fuentes a carpetas vecinas.
- Ante dudas sobre el uso del plugin, los flujos, archivos o resultados, preguntas
  de siguientes pasos o posibilidades y al ofrecer orientación, invocar
  `proyecto-docente-ayuda` como ayuda inline. Revisar el contexto disponible de la
  conversación y el estado pertinente del curso; no repetir decisiones conocidas.
  Resolver la duda sin iniciar tareas nuevas ni leer todo el corpus. Una aplicación
  por respuesta basta; continuar después el encargo ya autorizado.
- Invocar la skill de estilo solo a petición expresa para ese texto o para el curso. Para «en inglés técnico claro» usar `ingles-tecnico-claro-redaccion`; para «en español conciso» o «en español simplificado» usar `espanol-conciso-redaccion`. Cargarla junto con la skill del encargo si se piden ambas. Elegir un idioma no activa ningún estilo.
- Usar subagentes cuando el anfitrión lo permita y haya subtareas independientes
  cuya paralelización aporte una ventaja: por ejemplo, evaluar entregas distintas
  o preparar feedback de estudiantes distintos. No fragmentar tareas pequeñas
  ni delegar dependencias que todavía no estén resueltas.
- El agente principal fija criterios comunes y asigna a cada subagente un alcance,
  entradas mínimas, salida propia y comprobaciones. Evitar que varios agentes
  escriban el mismo archivo o reciban datos de otros estudiantes sin necesidad.
  El principal integra y revisa evidencias, cálculos, coherencia de criterios e
  identificadores; solo él consolida la hoja Moodle. Mantener revisión docente.
- Si una subtarea permite un modelo más sencillo y potencialmente más económico,
  preguntar al docente antes de cambiarlo: indicar tarea, modelo disponible,
  motivo y límites. No prometer ahorro ni precios no comprobados. Esperar una
  respuesta explícita; el silencio no autoriza el cambio. Reutilizar una elección
  ya autorizada para el mismo alcance y no preguntar por cada estudiante.
  Sin autorización, conservar el modelo actual o heredado. Solo ofrecer modelos
  que el anfitrión permita seleccionar; si no permite subagentes o elegir modelo,
  explicar la limitación y continuar con las capacidades disponibles, sin simularlo.
- Conservar el material aportado en `fuentes/` y crear las nuevas producciones
  en `materiales_generados/materiales/`, `materiales_generados/actividades/`, `materiales_generados/bancos/` o
  `materiales_generados/cuestionarios/`, en una carpeta estable por resultado. Separar documentos
  del alumnado y documentos docentes dentro de cada actividad o evaluación.
- Registrar cada producción con `_datos_internos/material-docente.json` y mostrar su estado
  en `LEEME.md`: borrador, revisado o listo-para-entregar. El estado no cambia
  su ubicación. Conservar una única ubicación por material, también cuando
  sirva como entrada de otro encargo. No trasladar originales sin autorización.
- Excluir `_datos_internos_proyecto/` y todas las carpetas `_datos_internos/` del corpus.
- Incorporar producciones al corpus solo si se seleccionan expresamente y su
  registro indica revisado o listo-para-entregar. No incorporar borradores,
  producciones sin registro válido, resultados ni el propio mapa. Incorporar
  `archivo/` solo si se elige expresamente. Respetar exclusiones incluso por enlaces.
- Mantener las entregas y exportaciones Moodle originales en
  `resultados/<actividad>/<convocatoria>/recibidos/` y las valoraciones, copias
  de calificaciones y feedback en `correccion/` del mismo lote, fuera de la wiki.
  Los nombres de las carpetas no gestionan permisos.
- Comprobar las entradas que requiere cada encargo; una carpeta vacía no bloquea
  trabajos que ya tengan contexto o adjuntos suficientes.
- Respetar estas instrucciones y consultar conflictos antes de modificarlas.
  Iniciar el proyecto no crea el Mapa docente ni invoca su creación.
- Al terminar cada tarea, consultar registros, archivos e índices pertinentes
  para sugerir el siguiente paso pendiente. Una carpeta o nombre de archivo
  por sí solos no acreditan un resultado terminado; señalar indicios no verificados.
  No iniciar otra tarea ni leer todo el curso para formular la sugerencia.
- Tras la puesta en marcha, recomendar crear el mapa con las fuentes elegidas;
  si ya existe y está registrado, ofrecer consultarlo o visualizarlo y elegir
  un flujo. Si la selección está pendiente, ayudar a concretarla; si se eligió
  trabajar sin fuentes, respetarlo y ofrecer tareas con los adjuntos disponibles.
- Para cuestionarios, usar cuatro modelos salvo otra indicación. Proponer cantidad
  de preguntas principales según conceptos y objetivos y explicar el reparto;
  las variantes no cuentan como cobertura adicional. Proponer también duración
  estimada ajustable. No incluir dos variantes de una principal en el mismo modelo.
- El mapa explica conceptos y relaciones con evidencia, condiciones, ejemplos y
  límites; usar originales para profundizar o verificar, sin tratarlos como lectura
  obligatoria de toda consulta cuando la wiki ya aporta evidencia suficiente.
- Flujos: actividad → evaluación de entregas cuando existan entregas identificadas
  y criterios; banco → modelos impresos cuando haya preguntas utilizables;
  modelos → feedback cuando haya resultados por pregunta y manifiesto.
  Si falta una entrada, explicar cuál y no dar por completada la fase anterior.
  Ofrecer también apuntes y diapositivas visuales individuales o infografías.
  No repetir fases ya acreditadas salvo petición de revisión o actualización.

""" + plugin_rule("es") + "\n\n" + END_MARKER
LEEME_CONTENT_V3 = """# Mi proyecto docente

Trabaja con el agente en esta carpeta. Las instrucciones están en `AGENTS.md` y
la selección de fuentes se guarda en `_datos_internos_proyecto/proyecto-docente.json`.

| Carpeta | Uso |
| --- | --- |
| `_datos_internos_proyecto/` | Configuración e inventario técnico del curso. |
| `fuentes/teoria/` | Apuntes, diapositivas y referencias aportados. |
| `fuentes/actividades/` | Actividades aportadas, actuales o de otros cursos. |
| `fuentes/evaluaciones/cuestionarios/` | Cuestionarios aportados, identificando curso y vigencia. |
| `fuentes/evaluaciones/bancos/` | Bancos aportados; se enlazan sin copiarlos. |
| `materiales_generados/materiales/` | Apuntes, infografías y diapositivas visuales creados. |
| `materiales_generados/actividades/` | Una carpeta por actividad con documentos del alumnado y del docente separados. |
| `materiales_generados/bancos/` | Nuevos bancos y el catálogo que enlaza los bancos utilizables. |
| `materiales_generados/cuestionarios/` | Una carpeta por cuestionario, con modelos y archivos docentes separados. |
| `mapa-docente/` | Wiki, lector y grafo cuando se creen. |
| `resultados/` | Un lote por actividad y convocatoria: recibidos originales y corrección; siempre fuera de la wiki. |
| `archivo/` | Material apartado; solo se usa si se selecciona expresamente. |

Los materiales aportados permanecen en `fuentes/`. Cada producción nueva tiene
una carpeta estable en `materiales_generados/`, un registro `_datos_internos/material-docente.json` y un
`LEEME.md` que muestra su estado: **borrador**, **revisado** o
**listo para entregar**. Cambiar de estado no mueve los documentos.
Un documento creado puede alimentar otra tarea sin copiarlo a `fuentes/`.
Las rúbricas completas y soluciones quedan separadas de los documentos estudiantiles.
Seleccionar un material para la wiki no autoriza su entrega al alumnado.

## Qué hacer ahora

Puedes preguntar en cualquier momento «¿Qué puedo hacer?», «¿Y ahora?» o
«¿Para qué sirve este archivo?». El agente utilizará la ayuda contextual del
plugin, revisando la conversación y el estado pertinente del curso; no necesitas
conocer nombres de skills ni volver a explicar decisiones ya disponibles.

Pide **«¿Qué puedo hacer ahora con mi asignatura?»**. El agente consultará la
configuración, los índices y los resultados pertinentes para sugerir el siguiente
paso pendiente. No iniciará tareas por su cuenta ni leerá todo el curso.

El recorrido recomendado es **iniciar el proyecto → crear el mapa docente →
elegir un flujo de trabajo**. Pide «Crea el mapa con las fuentes que he elegido».
Si ya existe, puedes consultarlo, visualizarlo o pedir que se actualice.
Si aún no has elegido fuentes, el agente te ayudará a concretarlas. Si has
preferido trabajar sin fuentes, puedes usar adjuntos sin necesidad de crear el mapa.

| Flujo o petición | Entradas para avanzar |
| --- | --- |
| «Diseñemos una actividad» → «Evalúa las entregas» | Materiales, conocimientos y condiciones para diseñar; enunciado, criterios, entregas identificadas y hoja Moodle para corregir. |
| «Crea un banco» → «Prepara modelos impresos» | Materiales y objetivos para el banco; bancos válidos, cobertura, cantidad de preguntas, modelos y dificultad para el cuestionario. |
| «Prepara modelos» → «Genera observaciones sobre las calificaciones» | Resultados detallados por pregunta, manifiesto de los modelos y hoja Moodle; una nota global no permite inferir dificultades conceptuales. |
| «Prepara apuntes», «Crea diapositivas visuales» o «Haz una infografía» | Fuentes, propósito y destinatarios; las diapositivas son visuales individuales, no presentaciones editables. |

Para los cuestionarios, el punto de partida son cuatro modelos. El agente
propondrá cantidad de preguntas y tiempo aproximado según los conceptos y tipos
de respuesta; puedes ajustar ambas cosas. Las variantes no son conceptos nuevos.

Al finalizar cada tarea, el agente propondrá pasos adecuados a los resultados
comprobados. Si solo encuentra indicios, los señalará y verificará lo necesario;
una carpeta vacía no demuestra que una fase esté hecha. Si faltan entregas o
respuestas, explicará qué debes aportar antes de corregir o generar feedback.
Puedes combinar tareas y estilos, por ejemplo «Crea la wiki en español simplificado» o «Prepara los apuntes en inglés técnico claro».

Las entregas y exportaciones originales de Moodle se guardan en
`resultados/<actividad>/<convocatoria>/recibidos/`; los informes, las copias de
calificaciones y el feedback se guardan en `correccion/` del mismo lote.
No se alteran las descargas originales ni se importan resultados automáticamente.
La rúbrica local no configura la calificación avanzada de Moodle.

La puesta en marcha deja la carpeta del mapa vacía. La wiki solo incorpora
materiales seleccionados; las producciones requieren un registro válido y estado
revisado o listo para entregar. Borradores, resultados y el propio mapa quedan fuera.

El catálogo de bancos se guarda en `materiales_generados/bancos/_datos_internos/`.
Cada cuestionario conserva selección, manifiesto y bancos congelados en su propia
carpeta `_datos_internos/`; consulta `LEEME.md` para abrir sus modelos.

Los nombres de las carpetas organizan los contenidos: no configuran permisos.
Una carpeta sincronizada con OneDrive o SharePoint sigue usando sus permisos y
su sincronización existentes. Comprueba que el agente haya leído `AGENTS.md`;
si su aplicación no lo carga, pídele expresamente que lo lea.
"""


def project_directories(config: dict) -> tuple[str, ...]:
    """Directorios del proyecto docente actual."""
    if config["structure"] == "curso-v4":
        if config.get("layout") == "numbered":
            from .portable import layout
            # The management directory is resolved separately, including existing aliases.
            return tuple(layout(config["naming"]["language"])[:-1])
        return tuple(path for paths in config["spaces"].values() for path in paths)
    return PROJECT_DIRECTORIES_V3


def _permanent_exclusions(config: dict) -> tuple[str, ...]:
    if config["structure"] == "curso-v4":
        return (*config["spaces"]["submissions"], *config["spaces"].get("notes", []), *config["spaces"]["generated"],
                *MANAGEMENT_NAMES, INTERNAL_PROJECT_DIR, ".agents")
    return PERMANENT_EXCLUSIONS


def _inside(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def _root(root) -> Path:
    candidate = Path(root).expanduser()
    if candidate.is_symlink():
        raise ValueError(diagnostic("La raíz del proyecto no puede ser un enlace simbólico."))
    path = candidate.resolve()
    if _inside(path, PLUGIN_ROOT):
        raise ValueError(diagnostic("El proyecto docente debe estar fuera de la instalación del plugin."))
    if path.exists() and not path.is_dir():
        raise ValueError(diagnostic("La raíz del proyecto debe ser una carpeta."))
    return path


def _relative(value, *, label="ruta") -> str:
    if not isinstance(value, str) or not value.strip() or "\\" in value or "\x00" in value:
        raise ValueError(diagnostic("{label}: se requiere una ruta relativa con separadores '/'.", label=label))
    path = PurePosixPath(value)
    if path.is_absolute() or PureWindowsPath(value).drive or ".." in path.parts or str(path) == ".":
        raise ValueError(diagnostic("{label}: la ruta debe permanecer dentro del proyecto.", label=label))
    if any(character in value for character in ("*", "?")):
        raise ValueError(diagnostic("{label}: no se admiten patrones glob; indica rutas exactas.", label=label))
    return path.as_posix()


def _has_symlink(root: Path, path: Path) -> bool:
    if not _inside(path, root):
        return True
    current = root
    for part in path.relative_to(root).parts:
        current /= part
        if current.is_symlink() or getattr(current, "is_junction", lambda: False)():
            return True
        if os.name == "nt" and current.exists():
            import stat
            if getattr(current.lstat(), "st_reparse_tag", None) == stat.IO_REPARSE_TAG_MOUNT_POINT:
                return True
    return False


def _safe_path(root: Path, relative: str) -> Path:
    path = root / relative
    for parent in path.parents:
        if parent == root:
            break
        if _inside(parent, root) and parent.exists() and not parent.is_dir():
            raise ValueError(diagnostic("Colisión con un archivo en la ruta: {relative}", relative=relative))
    if _has_symlink(root, path) or not _inside(path.resolve(), root):
        raise ValueError(diagnostic("Ruta insegura o enlace simbólico: {relative}", relative=relative))
    return path


def _paths(values, label) -> list[str]:
    if not isinstance(values, list):
        raise ValueError(diagnostic("{label} debe ser una lista de rutas relativas.", label=label))
    paths = [_relative(value, label=label) for value in values]
    if len(paths) != len(set(paths)):
        raise ValueError(diagnostic("{label} contiene rutas duplicadas.", label=label))
    return paths


def _within_relative(path: str, parent: str) -> bool:
    return path == parent or path.startswith(parent + "/")


def _validate_config(root: Path, data: dict) -> dict:
    if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        raise ValueError(diagnostic("schema_version debe ser 1."))
    if data.get("structure") == "curso-v4":
        from .spaces import validate_config
        return validate_config(root, data)
    if data.get("structure") != "curso-v3":
        raise ValueError("structure debe ser 'curso-v3'.")
    if data.get("questionnaire_paths") != QUESTIONNAIRE_PATHS_V3:
        raise ValueError("curso-v3 requiere las rutas de cuestionarios bajo materiales_generados.")
    sources = data.get("sources")
    if not isinstance(sources, dict) or type(sources.get("selected")) is not bool:
        raise ValueError("sources.selected debe ser true o false.")
    include = _paths(sources.get("include"), "sources.include")
    exclude = _paths(sources.get("exclude"), "sources.exclude")
    if not sources["selected"] and (include or exclude):
        raise ValueError("Una selección pendiente debe tener include y exclude vacíos.")
    if "map" not in data:
        raise ValueError("La configuración debe declarar map (null cuando no existe).")
    map_path = data["map"]
    if map_path is not None:
        map_path = _relative(map_path, label="map")
        index = _safe_path(root, map_path + "/index.md")
        if not index.is_file():
            raise ValueError("map debe señalar una carpeta con un index.md real existente.")
    excluded = list(_permanent_exclusions(data)) + ([map_path] if map_path else [])
    for relative in include:
        if INTERNAL_MATERIAL_DIR in PurePosixPath(relative).parts:
            raise ValueError(f"La carpeta {relative} está excluida permanentemente del corpus.")
        if any(_within_relative(relative, reserved) for reserved in excluded):
            raise ValueError(f"La carpeta {relative} está excluida permanentemente del corpus.")
        folder = _safe_path(root, relative)
        if folder.exists() and not folder.is_dir():
            raise ValueError(f"La fuente seleccionada debe ser una carpeta: {relative}")
    for relative in exclude:
        _safe_path(root, relative)
    result = copy.deepcopy(data)
    result["sources"]["include"] = include
    result["sources"]["exclude"] = exclude
    result["map"] = map_path
    return result


def _unique_json(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(diagnostic("Clave JSON duplicada: {key}", key=key))
        result[key] = value
    return result


def validate_material_record(path) -> dict:
    """Leer un registro de producción sin abrir los documentos asociados.

    El registro común acredita un estado declarado, no la calidad del contenido
    ni una autorización para publicar. Los registros específicos (actividad,
    banco, manifiesto) conservan sus propios contratos y comprobaciones.
    """
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Falta un registro de material regular: {path.name}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_json)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"No se puede leer {path.name}: {exc}") from exc
    if (not isinstance(data, dict) or type(data.get("schema_version")) is not int
            or data["schema_version"] != 1):
        raise ValueError(f"{path.name}: schema_version debe ser 1.")
    if not isinstance(data.get("id"), str) or not data["id"].strip():
        raise ValueError(f"{path.name}: id debe ser un identificador no vacío.")
    if not isinstance(data.get("type"), str) or data["type"] not in MATERIAL_TYPES:
        raise ValueError(f"{path.name}: type debe ser uno de {', '.join(sorted(MATERIAL_TYPES))}.")
    if not isinstance(data.get("status"), str) or data["status"] not in MATERIAL_STATUSES:
        raise ValueError(f"{path.name}: status debe ser borrador, revisado o listo-para-entregar.")
    return data


def enclosing_material_record(root, file, *, config=None) -> tuple[Path, dict] | None:
    """Buscar el registro más próximo dentro de creados; fallar cerrado.

    Un registro inválido o borrador en una subcarpeta prevalece sobre otro
    revisado situado por encima. No se siguen enlaces simbólicos.
    """
    root = _root(root)
    path = Path(file)
    if not path.is_absolute():
        path = root / _relative(str(path), label="material")
    created = root / "materiales_generados"
    if not _inside(path, created) or _has_symlink(root, path):
        return None
    # Los archivos aún inexistentes (p. ej. enlaces) heredan solo su carpeta.
    directory = path if path.is_dir() else path.parent
    # Un registro global o de categoría no acredita todas las
    # producciones de esa carpeta: cada resultado necesita su propio registro.
    while _inside(directory, created) and len(directory.relative_to(created).parts) >= 2:
        record = directory / INTERNAL_MATERIAL_DIR / MATERIAL_RECORD_NAME
        if record.exists() or record.is_symlink():
            if config is not None:
                relative = record.relative_to(root).as_posix()
                if any(_within_relative(relative, excluded) for excluded in config["sources"]["exclude"]):
                    return None
            return record, validate_material_record(record)
        directory = directory.parent
    return None


def load_project(root) -> dict:
    """Leer y validar la configuración sin recorrer ni leer las fuentes."""
    path = _root(root)
    config_file = project_config_path(path)
    if config_file is None:
        if _implicit_v4(path):
            from .spaces import defaults
            return _validate_config(path, defaults())
        raise ValueError(diagnostic("Falta {CONFIG_NAME}; inicia el proyecto o indica la raíz correcta.", CONFIG_NAME=CONFIG_NAME))
    try:
        data = json.loads(config_file.read_text(encoding="utf-8"), object_pairs_hook=_unique_json)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(diagnostic("No se puede leer {CONFIG_NAME}: {exc}", CONFIG_NAME=CONFIG_NAME, exc=exc)) from exc
    return _validate_config(path, data)


def _implicit_v4(root: Path) -> bool:
    agents = root / "AGENTS.md"
    if agents.is_symlink() or not agents.is_file():
        return False
    return COURSE_MARKER in agents.read_text(encoding="utf-8").splitlines()


def management_dir(root: Path, *, preferred=MANAGEMENT_DIR) -> str:
    """Elegir una única carpeta de gestión para lectura y escritura."""
    existing = [name for name in MANAGEMENT_NAMES if (root / name).exists() or (root / name).is_symlink()]
    if len(existing) > 1:
        raise ValueError(diagnostic("Hay dos carpetas de gestión del proyecto. Aclara cuál está activa."))
    return existing[0] if existing else preferred


def ensure_management_dir(root: Path, *, preferred=MANAGEMENT_DIR) -> Path:
    """Crear y ocultar solo la carpeta nueva; respetar los atributos existentes."""
    directory = _safe_path(root, management_dir(root, preferred=preferred))
    try:
        directory.mkdir()
    except FileExistsError:
        if directory.is_symlink() or not directory.is_dir():
            raise
        return directory
    try:
        if sys.platform == "darwin":
            os.chflags(directory, directory.stat().st_flags | stat.UF_HIDDEN)
        elif os.name == "nt":
            attrib = Path(os.environ["SystemRoot"]) / "System32" / "attrib.exe"
            subprocess.run([str(attrib), "+h", str(directory)], check=True)
    except (OSError, subprocess.CalledProcessError) as exc:
        directory.rmdir()
        raise OSError(diagnostic("No se pudo ocultar la carpeta de gestión: {directory}", directory=directory)) from exc
    return directory


def config_v4(root: Path) -> str:
    return f"{management_dir(root)}/{CONFIG_NAME}"


def project_config_path(root: Path) -> Path | None:
    """Localizar el contrato activo. La adopción v3 conserva la configuración anterior."""
    root = _root(root)
    if _safe_path(root, CONFIG_NAME).exists():
        raise ValueError(diagnostic("{CONFIG_NAME} en la raíz entra en conflicto con {CONFIG_V3}; aclara su función antes de iniciar el proyecto.", CONFIG_NAME=CONFIG_NAME, CONFIG_V3=CONFIG_V3))
    v3 = _safe_path(root, CONFIG_V3)
    v4 = _safe_path(root, config_v4(root))
    if v4.exists():
        if v3.exists():
            data = json.loads(v4.read_text(encoding="utf-8"), object_pairs_hook=_unique_json)
            if not isinstance(data, dict) or data.get("adopted_from") != CONFIG_V3:
                raise ValueError(diagnostic("Dos configuraciones sin registro de adopción: aclarar con el docente."))
        return v4
    return v3 if v3.exists() else None


def find_project(path) -> Path | None:
    """Encontrar la configuración más cercana en la ruta o sus antecesores."""
    candidate = Path(path).expanduser().resolve()
    if candidate.is_file():
        candidate = candidate.parent
    for parent in (candidate, *candidate.parents):
        if parent.name in (INTERNAL_PROJECT_DIR, *MANAGEMENT_NAMES):
            continue
        if _inside(parent, PLUGIN_ROOT):
            continue
        control = project_config_path(parent)
        if control is not None or _implicit_v4(parent):
            return parent
    return None


def supported_language(value):
    if value not in ("en", "es"):
        raise ValueError("Supported languages: en, es / Idiomas disponibles: en, es.")
    return value


def configured_language(config, purpose="materials"):
    """Resolve a stored preference while preserving courses without locale settings."""
    if purpose not in ("conversation", "materials"):
        raise ValueError(f"Unknown language purpose: {purpose}")
    preferences = config.get("languages", {})
    return supported_language(preferences.get(purpose, preferences.get("conversation", "es")))


def course_language(path=None, *, language=None, purpose="materials"):
    """An explicit per-task override never changes project configuration or paths."""
    if language is not None:
        return supported_language(language)
    from .course_outputs import output_project
    root = output_project(path) if path is not None else None
    return configured_language(load_project(root) if root else {}, purpose)


def _source_path_allowed(root, config: dict, file) -> tuple[Path, Path] | None:
    """Comprobar selección y exclusiones antes de cualquier lectura de registro."""
    try:
        root = _root(root)
        candidate = Path(file)
        if candidate.name in IGNORED_FILENAMES:
            return None
        if ".." in candidate.parts:
            return None
        if not candidate.is_absolute():
            candidate = root / _relative(str(candidate), label="fuente")
        candidate = Path(os.path.abspath(candidate))
        if not _inside(candidate, root):
            # macOS exposes /var and /tmp through system aliases. Resolve only
            # an ancestor matching the project root, preserving symlinks below it.
            for ancestor in candidate.parents:
                if ancestor.resolve() == root:
                    candidate = root / candidate.relative_to(ancestor)
                    break
        if not _inside(candidate, root) or _has_symlink(root, candidate):
            return None
        resolved = candidate.resolve()
        if not _inside(resolved, root):
            return None
        relative = candidate.relative_to(root).as_posix()
        sources = config["sources"]
        if config["structure"] == "curso-v4":
            from .spaces import corpus_policy
            sources = corpus_policy(root, config)
        if sources["selected"] is not True:
            return None
        excluded = list(_permanent_exclusions(config)) + sources["exclude"]
        if config.get("map"):
            excluded.append(config["map"])
        if any(_within_relative(relative, item) for item in excluded):
            return None
        if config["structure"] == "curso-v4":
            from .spaces import reserved, under
            if any(under(relative, item) for item in excluded) or reserved(relative):
                return None
            if not any(_within_relative(relative, r) for r in config["spaces"]["sources"]):
                return None
        if INTERNAL_MATERIAL_DIR in Path(relative).parts:
            return None
        if any(_within_relative(relative, item) for item in sources["include"]):
            return root, candidate
        return None
    except (ValueError, TypeError, KeyError, OSError):
        return None


def source_allowed(root, config: dict, file) -> bool:
    """Aplicar corpus y estado; solo lee metadatos de producciones seleccionadas."""
    paths = _source_path_allowed(root, config, file)
    if paths is None:
        return False
    root, candidate = paths
    if config["structure"] == "curso-v4":
        from .spaces import admitted_identity
        return admitted_identity(root, candidate)
    created = root / "materiales_generados"
    if not _inside(candidate, created):
        return True
    if candidate.name == MATERIAL_RECORD_NAME:
        return False
    try:
        record = enclosing_material_record(root, candidate, config=config)
        return record is not None and record[1]["status"] in CORPUS_MATERIAL_STATUSES
    except (ValueError, OSError, UnicodeError):
        return False


def _preference_proposal(manual, block, language):
    """Deduplicate known external rules. Refer uncertain instructions to the teacher."""
    def normalize(text):
        return " ".join(text.translate(str.maketrans("", "", "`*")).casefold().split())

    outside = normalize(manual)
    remaining = []
    for part, variants in ((PLUGIN_PREFERENCE, (*PLUGIN_PREFERENCE.values(), _MANUAL_PREFERENCE)),
                           (PLUGIN_OVERRIDE, PLUGIN_OVERRIDE.values())):
        for rule in variants:
            if normalize(rule) in outside:
                outside = outside.replace(normalize(rule), "", 1)
                break
        else:
            remaining.append(part[language])
    if len(remaining) < 2:
        replacement = " ".join(remaining) + "\n\n" if remaining else ""
        block = block.replace(plugin_rule(language) + "\n\n", replacement, 1)
    # A local rule can conflict even when the managed block is up to date.
    for sentence in re.split(r"[.!?;]", outside):
        if (re.search(r"copia de desarrollo|development copy", sentence)
                or (re.search(r"asistente-docente|plugin|habilidad|skill|codex", sentence)
                    and re.search(r"copia|copy|versi[oó]n|instalad[ao]|installed|repositorio|repository", sentence)
                    and re.search(r"prefer|priori|us[ae]|utiliz|choos|select|elegir|ignora|avoid", sentence))):
            return block, True
    return block, False


def _proposal(content: str, block: str = AGENTS_BLOCK_V3, *, language="es") -> dict | None:
    starts, ends = content.count(START_MARKER), content.count(END_MARKER)
    if not starts and not ends:
        manual = content
    elif starts == ends == 1 and content.index(START_MARKER) < content.index(END_MARKER):
        manual = content.partition(START_MARKER)[0] + "\n" + content.partition(END_MARKER)[2]
    else:
        manual = ""
    if plugin_rule(language) in block:
        block, conflict = _preference_proposal(manual, block, language)
        if conflict:
            return {"path": "AGENTS.md", "block": block, "proposed_content": None,
                    "reason": ("Confirm which plugin copy to use with the teacher before editing AGENTS.md."
                               if language == "en" else
                               "Confirmar con el docente qué copia del plugin usar antes de editar AGENTS.md.")}
    if block in content and starts == ends == 1:
        return None
    if starts == ends == 1 and content.index(START_MARKER) < content.index(END_MARKER):
        start = content.index(START_MARKER)
        end = content.index(END_MARKER) + len(END_MARKER)
        proposed = content[:start] + block + content[end:]
        reason = ("Update only the project block after reviewing conflicts with existing instructions." if language == "en" else
                  "Actualizar exclusivamente el bloque del proyecto; revisar conflictos con instrucciones existentes.")
    elif starts or ends:
        return {"path": "AGENTS.md", "reason": ("Incomplete or duplicate markers: resolve the conflict with the teacher." if language == "en" else
                                              "Marcadores incompletos o duplicados: resolver el conflicto con el docente."),
                "proposed_content": None, "block": block}
    else:
        proposed = content + ("\n" if content.endswith("\n") else "\n\n") + block + "\n"
        reason = ("Add the project block, preserve existing instructions and discuss conflicts." if language == "en" else
                  "Incorporar el bloque del proyecto respetando el contenido existente; consultar conflictos.")
    return {"path": "AGENTS.md", "reason": reason, "proposed_content": proposed,
            "block": block}


def _write_new(path: Path, content: str):
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(content)


def _replace_config(path: Path, content: str):
    """Sustituir únicamente la configuración cuya modificación se pidió."""
    if path.is_symlink():
        raise ValueError(diagnostic("No se puede sustituir un enlace simbólico: {path.name}", path=path))
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                         dir=path.parent, prefix=".proyecto-docente-", delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(content)
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def initialize_project(root, *, include=None, exclude=None, dry_run=False) -> dict:
    """Preparar el curso; nunca modificar AGENTS/LEEME preexistentes.

    ``include=None`` conserva la selección actual; ``include=[]`` expresa una
    selección explícita sin fuentes. ``dry_run`` no crea siquiera la raíz.
    """
    root = _root(root)
    existing_config = project_config_path(root)
    if existing_config == root / config_v4(root) or _implicit_v4(root):
        return initialize_course(root, include=include, exclude=exclude, dry_run=dry_run)
    config_relative = existing_config.relative_to(root).as_posix() if existing_config else CONFIG_V3
    controls = {}
    for name in (CONFIG_NAME, "AGENTS.md", "LEEME.md"):
        path = _safe_path(root, config_relative if name == CONFIG_NAME else name)
        if path.exists() and not path.is_file():
            raise ValueError(f"Colisión: {name} existe y no es un archivo.")
        controls[name] = path
    previous = load_project(root) if controls[CONFIG_NAME].exists() else None
    config = copy.deepcopy(previous) if previous is not None else {
        "schema_version": 1, "structure": "curso-v3",
        "questionnaire_paths": dict(QUESTIONNAIRE_PATHS_V3),
        "sources": {"selected": False, "include": [], "exclude": []}, "map": None,
    }
    directories = [_safe_path(root, name) for name in project_directories(config)]
    for path in directories:
        if path.exists() and not path.is_dir():
            raise ValueError(f"Colisión con un archivo: {path.relative_to(root)}")
    agents_block = AGENTS_BLOCK_V3
    leeme_content = LEEME_CONTENT_V3
    if isinstance(include, (str, bytes)) or isinstance(exclude, (str, bytes)):
        raise ValueError("include y exclude deben ser listas de rutas, no cadenas.")
    if include is not None:
        config["sources"] = {"selected": True, "include": list(include),
                             "exclude": list(exclude) if exclude is not None else config["sources"]["exclude"]}
    elif exclude is not None:
        if not config["sources"]["selected"]:
            raise ValueError("Elige include antes de establecer exclusiones.")
        config["sources"]["exclude"] = list(exclude)
    config = _validate_config(root, config)
    proposals = []
    if controls["AGENTS.md"].exists():
        proposal = _proposal(controls["AGENTS.md"].read_text(encoding="utf-8"), agents_block)
        if proposal:
            proposals.append(proposal)
    if controls["LEEME.md"].exists() and controls["LEEME.md"].read_text(encoding="utf-8") != leeme_content:
        proposals.append({"path": "LEEME.md", "reason": "Conservar la guía existente; integrar esta propuesta solo tras revisión.",
                          "proposed_content": leeme_content})
    create = [path.relative_to(root).as_posix() + "/" for path in directories if not path.exists()]
    new_files = {}
    if not controls["AGENTS.md"].exists():
        new_files["AGENTS.md"] = "# Instrucciones del proyecto docente\n\n" + agents_block + "\n"
    if not controls["LEEME.md"].exists():
        new_files["LEEME.md"] = leeme_content
    config_content = json.dumps(config, ensure_ascii=False, indent=2) + "\n"
    if previous is None:
        new_files[config_relative] = config_content
    create += list(new_files)
    updated = [config_relative] if previous is not None and previous != config else []
    if not dry_run:
        root.mkdir(parents=True, exist_ok=True)
        for path in directories:
            _safe_path(root, path.relative_to(root).as_posix()).mkdir(parents=True, exist_ok=True)
        for name, content in new_files.items():
            _write_new(_safe_path(root, name), content)
        if updated:
            _replace_config(_safe_path(root, config_relative), config_content)
    return {"status": "dry_run" if dry_run else "pending_approval" if proposals else "ok",
            "root": str(root), "config": config, "created": [] if dry_run else create,
            "would_create": create if dry_run else [], "updated": [] if dry_run else updated,
            "would_update": updated if dry_run else [], "proposals": proposals,
            "wiki_created": False,
            "warnings": (["La selección de fuentes está pendiente."] if not config["sources"]["selected"] else [])}


def _readable(path: Path, directory=False) -> bool:
    try:
        mode = path.stat().st_mode
        if os.name != "nt" and (not mode & 0o444 or directory and not mode & 0o111):
            return False
        return os.access(path, os.R_OK | (os.X_OK if directory else 0))
    except OSError:
        return False


def _scan_source(root: Path, config: dict, relative: str) -> dict:
    folder = root / relative
    report = {"path": relative, "status": "ok", "files": [], "inaccessible": [], "excluded_entries": 0}
    if not folder.exists():
        report["status"] = "missing"
        return report
    seen_files = 0

    def walk(directory):
        nonlocal seen_files
        if not _readable(directory, directory=True):
            report["inaccessible"].append(directory.relative_to(root).as_posix())
            return
        try:
            with os.scandir(directory) as entries:
                entries = sorted(entries, key=lambda entry: entry.name)
        except OSError:
            report["inaccessible"].append(directory.relative_to(root).as_posix())
            return
        for entry in entries:
            if entry.name in IGNORED_FILENAMES:
                continue
            path = Path(entry.path)
            if _source_path_allowed(root, config, path) is None:
                report["excluded_entries"] += 1
                continue
            try:
                if entry.is_dir(follow_symlinks=False):
                    walk(path)
                elif entry.is_file(follow_symlinks=False):
                    if not source_allowed(root, config, path):
                        report["excluded_entries"] += 1
                        continue
                    seen_files += 1
                    if _readable(path):
                        report["files"].append(path.relative_to(root).as_posix())
                    else:
                        report["inaccessible"].append(path.relative_to(root).as_posix())
                else:
                    report["inaccessible"].append(path.relative_to(root).as_posix())
            except OSError:
                report["inaccessible"].append(path.relative_to(root).as_posix())

    if _source_path_allowed(root, config, folder) is not None:
        walk(folder)
    else:
        report["excluded_entries"] += 1
    if report["inaccessible"]:
        report["status"] = "inaccessible"
    elif not report["files"]:
        report["status"] = "no_selected_files" if seen_files or report["excluded_entries"] else "empty"
    return report


@with_diagnostics
def check_project(root, *, language=None) -> dict:
    """Diagnóstico de estructura y corpus; no bloquea otras tareas del agente."""
    report = {"status": "ok", "errors": [], "warnings": [], "sources": [],
              "selected_files": [], "selection_status": "pending", "missing_directories": []}
    try:
        root = _root(root)
        english = language == "en"
        report["root"] = str(root)
        if project_config_path(root) is None and not _implicit_v4(root):
            report["status"] = "incomplete"
            report["warnings"].append(f"Missing {CONFIG_NAME}. Set up the course or supply the required inputs." if english else
                                      f"Falta {CONFIG_NAME}; inicia el proyecto o proporciona las entradas del encargo.")
            return report
        config = load_project(root)
        english = (supported_language(language) if language else configured_language(config, "conversation")) == "en"
        if config["structure"] == "curso-v4":
            from .spaces import corpus_policy
            if "layout" not in config and config.get("naming"):
                from .portable import compatible_roles, layout
                lang = config["naming"]["language"]
                if compatible_roles(config["spaces"], lang):
                    missing = [d for d in layout(lang)[:-1] if not _safe_path(root, d).is_dir()]
                    if missing:
                        report["optional_directories"] = missing
                        report["warnings"].append(
                            "Confirm numbered or custom layout before adding folders." if english else
                            "Confirma el esquema numerado o personalizado antes de añadir carpetas.")
            policy = corpus_policy(root, config)
            config["sources"] = policy
            if policy.get("review"):
                report["warnings"].append(("Confirm the selected source identities: " if english else "Confirmar las identidades de la selección: ") + ", ".join(policy["review"]))
        report["config"] = config
        for relative in project_directories(config):
            path = _safe_path(root, relative)
            if not path.is_dir():
                report["missing_directories"].append(relative)
        for name in (("AGENTS.md",) if config["structure"] == "curso-v4" else ("AGENTS.md", "LEEME.md")):
            path = _safe_path(root, name)
            if not path.is_file():
                report["warnings"].append(f"Missing {name}." if english else f"Falta {name}.")
        if report["missing_directories"]:
            report["warnings"].append("Some course folders are missing." if english else "Faltan carpetas de la estructura del curso.")
        if not config["sources"]["selected"]:
            report["warnings"].append("Choose the source folders for the course map." if english else "La selección de fuentes está pendiente.")
        else:
            report["selection_status"] = "selected" if config["sources"]["include"] else "none"
            for relative in config["sources"]["include"]:
                report["sources"].append(_scan_source(root, config, relative))
            report["selected_files"] = sorted({file for source in report["sources"] for file in source["files"]})
            if not config["sources"]["include"]:
                report["warnings"].append("No sources were selected for the map." if english else "Se ha elegido no incorporar fuentes: no_selected_files.")
            labels = {"missing": "carpeta inexistente", "empty": "carpeta vacía",
                      "no_selected_files": "sin archivos seleccionados", "inaccessible": "archivos o carpetas no accesibles"}
            if english:
                labels = {"missing": "folder not found", "empty": "empty folder", "no_selected_files": "no files selected",
                          "inaccessible": "some files or folders could not be accessed"}
            for source in report["sources"]:
                if source["status"] != "ok":
                    report["warnings"].append(f"{source['path']}: {labels[source['status']]}.")
        if report["warnings"]:
            report["status"] = "incomplete"
    except (ValueError, OSError, UnicodeError) as exc:
        report["status"] = "invalid"
        report["errors"].append(str(exc))
    return report


def plan_migration(root, moves) -> dict:
    """Entrada común para la propuesta no mutante de migración."""
    from .migration import plan_migration as prepare
    return prepare(root, moves)


def initialize_course(root, *, spaces=None, notes=None, include=None, exclude=None, dry_run=False, adopt_v3=False,
                      language=None, output_language=None, portable=False, wiki_mode=None, layout_language=None, layout_mode=None):
    """Preparar o adoptar un curso v4. Ver initialize_project para el contrato v3."""
    from .spaces import initialize
    with use_language(course_language(root, language=language, purpose="conversation")):
        return initialize(root, spaces=spaces, notes=notes, include=include, exclude=exclude,
                          dry_run=dry_run, adopt_v3=adopt_v3, language=language, output_language=output_language,
                          portable=portable, wiki_mode=wiki_mode, layout_language=layout_language, layout_mode=layout_mode)
