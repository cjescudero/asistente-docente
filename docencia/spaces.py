"""Espacios configurables e incorporación voluntaria de cursos, sin mover documentos."""
from __future__ import annotations

import copy
import json
import os
import stat
import sys
import unicodedata
from functools import lru_cache
from pathlib import PurePosixPath

from .project_text import diagnostic
from . import project as p

RESERVED = frozenset({".agents", ".git", ".venv", "venv", "__pycache__", "node_modules",
                      ".pytest_cache", ".codex", ".claude", p.INTERNAL_PROJECT_DIR,
                      p.INTERNAL_MATERIAL_DIR, *p.MANAGEMENT_NAMES})


def key(value):
    """Comparación conservadora en volúmenes con distinta normalización o uso de mayúsculas."""
    return unicodedata.normalize("NFC", value).casefold()


def under(relative, parent):
    return p._within_relative(key(relative), key(parent))


def reserved(relative):
    blocked = {key(part) for part in RESERVED}
    return any(key(part) in blocked for part in PurePosixPath(relative).parts)


def defaults(language="es"):
    return {"schema_version": 1, "structure": "curso-v4", "spaces": copy.deepcopy(p.ENGLISH_SPACES if language == "en" else p.DEFAULT_SPACES),
            "sources": {"selected": False, "include": [], "exclude": []}, "map": None}


def validate_config(root, data, *, preview_index=None):
    result = copy.deepcopy(data)
    if result.get("wiki_mode", "cumulative") not in ("manual", "cumulative", "automatic"):
        raise ValueError("Modalidad de mejora inválida / Invalid wiki_mode")
    preferences = result.get("languages", {})
    if not isinstance(preferences, dict) or preferences.keys() - {"conversation", "materials"}:
        raise ValueError("languages accepts conversation and materials (en/es).")
    for value in preferences.values():
        p.supported_language(value)
    spaces = result.get("spaces")
    required = set(p.DEFAULT_SPACES)
    if not isinstance(spaces, dict) or not required <= spaces.keys() <= required | {"notes"}:
        raise ValueError(diagnostic("spaces requiere sources, generated y submissions; notes es opcional."))
    from .portable import compatible_roles, layout
    if "layout" in result and result["layout"] not in ("custom", "numbered"):
        raise ValueError("Invalid layout / Esquema no válido")
    if result.get("layout") == "numbered" and not compatible_roles(
            spaces, result.get("naming", {}).get("language")):
        raise ValueError("Numbered layout requires standard roots / Usa las raíces del esquema numerado")
    organization = [layout(lang)[1] for lang in ("es", "en")]
    roots = []
    for role, values in spaces.items():
        paths = p._paths(values, role)
        if not paths:
            raise ValueError(diagnostic("Elegir al menos una carpeta para el espacio {role}.", role=role))
        for relative in paths:
            if role in ("sources", "generated") and any(under(relative, d) for d in organization):
                raise ValueError("Private course administration / Organización del curso reservada")
            if reserved(relative) or key(relative.split("/")[0]) in {"agents.md", "leeme.md", key(p.CONFIG_NAME)}:
                raise ValueError(diagnostic("Espacio reservado: {relative}", relative=relative))
            if any(under(relative, other) or under(other, relative) for other in roots):
                raise ValueError(diagnostic("Las raíces de los espacios deben ser independientes: {relative}", relative=relative))
            path = p._safe_path(root, relative)
            if path.exists() and not path.is_dir():
                raise ValueError(diagnostic("Colisión con un archivo: {relative}", relative=relative))
            roots.append(relative)
        spaces[role] = paths
    sources = result.get("sources")
    if not isinstance(sources, dict) or type(sources.get("selected")) is not bool:
        raise ValueError(diagnostic("La selección del corpus requiere sources.selected."))
    for field in ("include", "exclude"):
        sources[field] = p._paths(sources.get(field), f"sources.{field}")
        for relative in sources[field]:
            path = p._safe_path(root, relative)
            if field == "include" and (
                reserved(relative) or not any(p._within_relative(relative, r) for r in spaces["sources"])
                or (path.exists() and not path.is_dir())
            ):
                raise ValueError(diagnostic("Seleccionar solo carpetas del espacio de material de la asignatura: {relative}", relative=relative))
    bindings = result.get("source_bindings", {})
    if not isinstance(bindings, dict) or set(bindings) - {"include", "exclude"}:
        raise ValueError(diagnostic("Identidades de selección del corpus no válidas."))
    for value in bindings.values():
        if not isinstance(value, dict):
            raise ValueError(diagnostic("Se esperaba un registro de identidades por ruta."))
        for name, token in value.items():
            if p._relative(name) != name:
                raise ValueError(diagnostic("Ruta de identidad no normalizada."))
            if (not isinstance(token, list) or len(token) != 4 or type(token[0]) is not int
                or type(token[1]) is not int or token[1] <= 0
                or not (token[2] is None or type(token[2]) is int) or token[3] not in ("file", "dir")):
                raise ValueError(diagnostic("Identificador físico de selección no válido."))
    if not sources["selected"] and (sources["include"] or sources["exclude"]):
        raise ValueError(diagnostic("La selección pendiente requiere listas vacías."))
    if "map" not in result:
        raise ValueError(diagnostic("Falta el estado de mapa del curso."))
    if result["map"] is not None:
        m = p._relative(result["map"])
        # Solo los mapas ya existentes procedentes de v3 pueden quedar fuera del espacio generado.
        legacy_map = result.get("adopted_from") == p.CONFIG_V3 and m == result.get("adopted_map")
        outside_map = spaces["sources"] + spaces["submissions"] + spaces.get("notes", [])
        if reserved(m) or any(under(m, r) or under(r, m) for r in outside_map):
            raise ValueError(diagnostic("La wiki no puede solaparse con las fuentes, las entregas ni las notas del curso."))
        if not legacy_map and not any(p._within_relative(m, r) and m != r for r in spaces["generated"]):
            raise ValueError(diagnostic("La wiki debe ubicarse dentro del espacio generado."))
        if not p._safe_path(root, preview_index or (m + "/index.md")).is_file():
            raise ValueError(diagnostic("map requiere un índice real."))
        result["map"] = m
    return result


class CorpusPolicy(dict):
    """Instantánea de la política efectiva para una operación de lectura."""


def _source_domain(config, name):
    roles = config["spaces"]
    return any(under(name, base) for base in roles["sources"] + roles["generated"]) and not (
        reserved(name) or any(part.startswith(".") for part in PurePosixPath(name).parts)
        or (config.get("map") and under(name, config["map"])))


def _identity(path):
    st = path.lstat()
    if not st.st_ino or stat.S_ISLNK(st.st_mode) or getattr(path, "is_junction", lambda: False)():
        return None
    if stat.S_ISREG(st.st_mode) and st.st_nlink > 1:
        return None
    if not (stat.S_ISDIR(st.st_mode) or stat.S_ISREG(st.st_mode)):
        return None
    if (getattr(st, "st_file_attributes", 0) & (0x1000 | 0x400000)
        or getattr(st, "st_flags", 0) & 0x40000000
        or getattr(st, "st_reparse_tag", 0) == getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", -1)):
        return None
    birth = getattr(st, "st_birthtime_ns", None)
    if birth is None and hasattr(st, "st_birthtime"):
        birth = int(st.st_birthtime * 1e9)
    return [st.st_dev, st.st_ino, birth, "dir" if stat.S_ISDIR(st.st_mode) else "file"]


def _observe(root, config, path, *, descend, found, unavailable):
    # Esta inspección registra metadatos físicos, nunca abre el contenido.
    if path in found or not _source_domain(config, path):
        return
    try:
        parent = PurePosixPath(path).parent.as_posix()
        parent_path = root if parent == "." else p._safe_path(root, parent)
        candidate = parent_path / PurePosixPath(path).name
        if candidate.is_symlink() or getattr(candidate, "is_junction", lambda: False)():
            return
        token = _identity(candidate)
        if token is None:
            unavailable.add(path)
            return
        found[path] = token
        if descend and token[-1] == "dir":
            with os.scandir(candidate) as entries:
                for entry in entries:
                    _observe(root, config, f"{path}/{entry.name}", descend=True,
                             found=found, unavailable=unavailable)
    except FileNotFoundError:
        pass
    except (ValueError, OSError):
        unavailable.add(path)


def _capture(root, config, field):
    found, unavailable = {}, set()
    for path in config["sources"][field]:
        _observe(root, config, path, descend=field == "exclude", found=found, unavailable=unavailable)
    if unavailable:
        raise ValueError(diagnostic("No se pudo verificar la selección: ") + ", ".join(sorted(unavailable)))
    return found


def corpus_policy(root, config, *, refresh=False):
    """Resolver una selección por identidad física sin abrir material docente.

    La configuración conserva lo autorizado. Los cambios de ruta solo se siguen
    dentro de los espacios ya asignados. Una exclusión perdida bloquea las
    lecturas de esos espacios hasta recuperar su identidad o revisar la selección.
    refresh incorpora metadatos de nuevos descendientes excluidos al reconciliar.
    """
    sources = config["sources"]
    if config["structure"] != "curso-v4" or isinstance(sources, CorpusPolicy):
        return sources
    bindings = config.get("source_bindings", {})
    bound_in = bindings.get("include", {})
    bound_out = bindings.get("exclude", {})
    paths_to_check = set(bound_in) | set(bound_out)
    known, unavailable = {}, set()
    renamed = {}
    for name in paths_to_check:
        _observe(root, config, name, descend=False, found=known, unavailable=unavailable)
    missing = {name for name in paths_to_check if known.get(name) != (bound_out.get(name) or bound_in[name])}
    if missing:
        inventory = {}
        for name in config["spaces"]["sources"] + config["spaces"]["generated"]:
            _observe(root, config, name, descend=True, found=inventory, unavailable=unavailable)
        candidates = {}
        for name, token in inventory.items():
            candidates.setdefault(tuple(token), []).append(name)
        for name in missing:
            matches = candidates.get(tuple(bound_out.get(name) or bound_in[name]), [])
            if len(matches) == 1:
                renamed[name] = matches[0]
    include = []
    for name in sources["include"]:
        if name not in missing:
            include.append(name)
        elif name in renamed and any(p._within_relative(renamed[name], r) for r in config["spaces"]["sources"]):
            include.append(renamed[name])
    excluded = set(sources["exclude"])
    excluded.update(renamed[name] for name in renamed if name in bound_out)
    uncertain = [name for name in missing if name in bound_out and (name not in renamed or name in known)]
    review = sorted(set(uncertain) | {name for name in missing if name in bound_in and renamed.get(name) not in include})
    if refresh:
        # Incorporar archivos añadidos a una rama excluida (también si cambió
        # de nombre) antes de permitir que se trasladen fuera de ella.
        captured = {}
        for name in excluded:
            _observe(root, config, name, descend=True, found=captured, unavailable=unavailable)
        updated = copy.deepcopy(bindings)
        out = updated.setdefault("exclude", {})
        expected = {tuple(token) for token in out.values()}
        for name, token in captured.items():
            if name not in out and tuple(token) not in expected:
                out[name] = token
                expected.add(tuple(token))
        inc = updated.setdefault("include", {})
        for name in sources["include"]:
            if name not in inc:
                _observe(root, config, name, descend=False, found=inc, unavailable=unavailable)
        if updated != bindings and (out or inc):
            destination = p._safe_path(root, p.config_v4(root))
            with destination.open(encoding="utf-8") as handle:
                active = json.load(handle, object_pairs_hook=p._unique_json)
            if active.get("source_bindings", {}) != bindings or active["sources"] != sources:
                raise ValueError(diagnostic("Cambió la selección del corpus; repetir la reconciliación."))
            active["source_bindings"] = updated
            p._replace_config(destination, json.dumps(active, ensure_ascii=False, indent=2) + "\n")
    if uncertain or unavailable:
        # Una copia entre volúmenes o un cambio de permisos impide garantizar
        # el destino de los archivos excluidos sin inspeccionar su contenido.
        excluded.update(config["spaces"]["sources"] + config["spaces"]["generated"])
        review = sorted(set(review) | unavailable)
    return CorpusPolicy(selected=sources["selected"], include=include,
                        exclude=sorted(excluded), review=review)


@lru_cache(maxsize=8)
def _restricted_identities(root, signature):
    """Cargar una vez por sustitución atómica del catálogo."""
    from .catalog import read_catalog
    ledger = read_catalog(root)
    paths = {key(x) for x in ledger.get("identity_questions", {})}
    physical = set()
    for record in ledger["materials"].values():
        if record.get("presence") == "present" and (
            record.get("origin") == "teacher" or record.get("consolidation") == "consolidated"
        ):
            continue
        if record.get("path"):
            paths.add(key(record["path"]))
        token = record.get("physical_id") or {}
        if token.get("ino"):
            physical.add((token.get("dev"), token["ino"]))
    return paths, physical


def admitted_identity(root, candidate):
    """Consultar incluso el inode previo si se movió un borrador sin reconciliar."""
    from .catalog import CATALOG, PENDING_TX
    try:
        metadata = candidate.lstat()
    except FileNotFoundError:
        metadata = None
    if metadata and stat.S_ISREG(metadata.st_mode) and metadata.st_nlink > 1:
        # Los demás nombres podrían pertenecer al espacio privado de Entregas.
        return False
    catalog = p._safe_path(root, f"{p.management_dir(root)}/{CATALOG}")
    if p._safe_path(root, f"{p.management_dir(root)}/{PENDING_TX}").exists():
        return False
    try:
        metadata = catalog.stat()
    except FileNotFoundError:
        return True
    paths, physical = _restricted_identities(root, (metadata.st_dev, metadata.st_ino,
                                                   metadata.st_size, metadata.st_mtime_ns))
    if not paths and not physical:
        return True
    current = candidate
    while current != root:
        if key(current.relative_to(root).as_posix()) in paths:
            return False
        if physical:
            try:
                info = current.lstat()
            except FileNotFoundError:
                pass
            else:
                if (info.st_dev, info.st_ino) in physical:
                    return False
        current = current.parent
    return True


def resolve_space(root, role, destination=None, *, config=None):
    """Elegir un destino concreto en los espacios asignados al papel solicitado."""
    root = p._root(root)
    config = p.load_project(root) if config is None else config
    if config.get("structure") != "curso-v4" or role not in config["spaces"]:
        raise ValueError(diagnostic("El espacio solicitado debe estar asignado en curso-v4: {role}.", role=role))
    choices = config["spaces"][role]
    if destination is None:
        if len(choices) != 1:
            raise ValueError(diagnostic("Elige una de las carpetas para {role}: ", role=role) + ", ".join(choices))
        destination = choices[0]
    destination = p._relative(destination)
    if reserved(destination) or not any(p._within_relative(destination, folder) for folder in choices):
        raise ValueError(diagnostic("El destino no pertenece al espacio {role}: {destination}", destination=destination, role=role))
    return p._safe_path(root, destination)


def _layout_rule(config, *, en):
    mode = config.get("layout")
    if mode == "numbered":
        from .portable import layout
        area = layout(config["naming"]["language"])[1]
        rule = (f"Complete numbered layout (numbered). Check 01–07, including empty subfolders. "
                f"Keep course administration in `{area}/`." if en else
                f"Árbol numerado completo (numbered). Comprobar 01–07 y sus subcarpetas vacías. "
                f"Guardar la organización del curso en `{area}/`.")
    elif mode == "custom":
        rule = ("Custom layout (custom). Keep the agreed paths. Check only assigned folders." if en else
                "Estructura personalizada (custom). Respetar las rutas acordadas. Comprobar solo las asignadas.")
    else:
        rule = ("Layout unspecified. Preserve existing paths and ask before adopting the numbered tree." if en else
                "Modalidad sin registrar. Conservar las rutas y consultar antes de adoptar el árbol numerado.")
    return rule + (" Preview missing folders before repair. Preserve originals and source selection. "
                   "Keep course administration, assessments, submissions and private reports out of the "
                   "teaching catalogue, course map and student views, even through links. Check storage permissions separately."
                   if en else
                   " Previsualizar las carpetas faltantes antes de reparar. Conservar originales y selección de fuentes. "
                   "Excluir organización del curso, evaluaciones, entregas e informes privados del catálogo docente, "
                   "el mapa y las vistas del alumnado, incluso por enlaces. Comprobar aparte los permisos de almacenamiento.")


def instructions(config):
    if p.configured_language(config, "conversation") == "en":
        return _english_instructions(config)
    roles = {"sources": "Material de la asignatura", "generated": "Material generado por IA",
             "submissions": "Entregas"}
    marker = p.COURSE_MARKER if config["spaces"] == p.DEFAULT_SPACES else "<!-- asistente-docente:espacios-configurados -->"
    lines = [p.START_MARKER, marker, "## Proyecto docente", ""]
    for role, label in roles.items():
        lines.append(f"- {label}: " + ", ".join(f"`{path}/`" for path in config["spaces"][role]) + ".")
    if "notes" in config["spaces"]:
        paths = ", ".join(f"`{path}/`" for path in config["spaces"]["notes"])
        lines.extend([f"- Notas del curso: {paths}.",
                      "", "Guardar aquí las ideas y la planificación que el docente desee editar. "
                      "Mantener estas notas fuera del catálogo docente, el mapa y las vistas del alumnado. "
                      "Incorporar una nota concreta como referencia solo por encargo expreso, acordando "
                      "su destino y audiencia. La carpeta conserva sus permisos de almacenamiento."])
    lines.extend(["", p.plugin_rule("es"), "", _layout_rule(config, en=False)])
    if config.get("languages"):
        lines.append(f"\nIdioma predeterminado de los materiales: {p.configured_language(config)}. "
                     "Respetar las excepciones para cada encargo y citar los títulos y localizadores originales.")
    lines.extend(["", """Respetar las carpetas y las decisiones del docente. Consultar en la carpeta de gestión del proyecto la selección de fuentes, el catálogo y las incidencias cuando existan. Clasificar unidades lógicas con IDs estables, conservar las agrupaciones y dar prioridad a las confirmaciones del docente. Mantener separados ubicación, procedencia, acceso y estado.

Para reorganizar el curso o mover o renombrar un original, invocar `proyecto-docente-inicializacion-adaptacion`. Mostrar cada origen y destino exactos y esperar la confirmación explícita del docente en un turno posterior, incluso si la petición inicial ya indica ambas rutas. Aplicar solo los traslados confirmados. Promover material generado a referencia oficial únicamente por decisión expresa.

Al primer trabajo de cada sesión con el curso, invocar `proyecto-docente-revision-coherencia`. Comparar primero solo metadatos. Avisar siempre de los cambios detectados y de qué se va a procesar. Advertir antes de una posible demora. Acotar la revisión a las dependencias necesarias, reutilizar comprobaciones y registrar resultados al terminar. Sin tareas programadas ni inventarios completos en la conversación. Mantener la ayuda y las consultas en solo lectura. Comprobar la cobertura del mapa al primer uso semanal y ante cambios, pedir permiso para actualizarlo y ofrecer una revisión general mensual. Proteger ediciones manuales, notas y modelos utilizados. Verificar la versión distribuida de cada convocatoria antes de evaluar y suspender solo el uso afectado por una duda relevante.

Conservar el mismo identificador de actividad en la definición reutilizable, la planificación reservada del curso (asignaciones, fechas y orden) y la evaluación (evidencias y resultados). Excluir planificación y evaluación del catálogo y del mapa. Revisar los datos personales antes de consolidar.

Usar las carpetas de Entregas únicamente para los procesos de evaluación correspondientes. Separar originales y resultados. Para el libro, leer solo cabeceras del Excel de Moodle y usar el listado oficial. Conservar un acumulado en `Correcciones/` y una sola carpeta por actividad. Una nueva evaluación parte de cero y sustituye la anterior tras validarla, salvo indicación expresa. Excluir entregas, calificaciones y comentarios individuales del catálogo docente, búsqueda y wiki, incluso al seguir enlaces.

Invocar la skill de estilo solo a petición expresa para ese texto o para el curso. Para «en inglés técnico claro» usar `ingles-tecnico-claro-redaccion`; para «en español conciso» o «en español simplificado» usar `espanol-conciso-redaccion`. Cargarla junto con la skill del encargo si se piden ambas. Elegir un idioma no activa ningún estilo. Invocar `proyecto-docente-ayuda` ante dudas de uso y siguientes pasos. Si aún no se ha decidido, preguntar si se desea crear el mapa con todo el material docente admisible. Respetar exclusiones. Consultar el mapa desde index.md, seguir las páginas relevantes y acudir a los originales cuando haga falta. Citar las fuentes autorizadas. Tras consultar el mapa desde cualquier skill, aplicar wiki_mode de proyecto-docente.json (cumulative por defecto). Registrar solo propuestas docentes verificables en gestión para revisión conjunta. En manual preguntar por cada una y en automatic incorporar solo mejoras comprobadas sin conflictos.

Usar subagentes cuando el anfitrión lo permita y haya trabajo independiente. Compartir solo los datos necesarios. El agente principal revisa e integra, y solo él consolida la hoja Moodle. Consultar al docente antes de cambiar a un modelo más sencillo y respetar su elección para el lote. Reservar soluciones y rúbricas completas al docente. Para cuestionarios, conservar los modelos, manifiesto y bancos congelados. Consultar conflictos antes de modificar instrucciones anteriores.""", p.END_MARKER])
    text = "\n".join(lines)
    if config.get("naming"):
        text = text.replace("- Entregas: ", "- Evaluaciones: ").replace("carpetas de Entregas", "carpetas de evaluaciones").replace(
            "un acumulado en `Correcciones/`", "un CSV acumulativo en la raíz de evaluaciones")
        text = text.replace(p.END_MARKER, "Usar nombres nuevos en ASCII con minúsculas y guiones. Conservar los nombres originales. Para actividades numeradas con título, incluir tipo, número de dos dígitos y título breve en la carpeta.\n" + p.END_MARKER)
    return text


def _english_instructions(config):
    labels = {"sources": "Course materials", "generated": "AI-generated materials",
              "submissions": "Student submissions", "notes": "Course notes"}
    marker = p.COURSE_MARKER if config["spaces"] == p.DEFAULT_SPACES else "<!-- asistente-docente:espacios-configurados -->"
    lines = [p.START_MARKER, marker, "## Teaching project", ""]
    for role, paths in config["spaces"].items():
        lines.append(f"- {labels[role]}: " + ", ".join(f"`{path}/`" for path in paths) + ".")
    lines.extend(["", p.plugin_rule("en"), "", _layout_rule(config, en=True), ""])
    if "notes" in config["spaces"]:
        lines.append("Keep the teacher's notes outside the catalogue, course map and student views. "
                     "Consolidate a specific note only on request after agreeing its audience and destination. "
                     "Folder names do not change storage permissions.")
    lines.extend(["", f"Default language for materials: {p.configured_language(config)}. "
                  "Follow the teacher's language in conversation and any language requested for this task. "
                  "Keep original source titles and locators when citing material in another language.",
                  "", """Respect the teacher's folders and decisions. Consult the selected sources, catalogue and incidents in the project management folder when needed. Classify logical units with stable IDs. Preserve groupings and give priority to the teacher's confirmations. Track location, origin, access and status separately.

Invoke `proyecto-docente-inicializacion-adaptacion` to reorganise the course or move or rename an original. Show the exact source and destination for each move and wait for the teacher's explicit confirmation in a later turn, even if the first request gives both paths. Apply only the confirmed moves. Promote generated content to course materials only on explicit request.

Invoke `proyecto-docente-revision-coherencia` on first course use each session. Check metadata first. Always tell the teacher what changed and what you are checking. Warn before a likely delay. Reuse checks, inspect only relevant dependencies and record results afterwards. Avoid scheduled jobs and full inventories in chat. Keep help and queries read-only. Check map coverage on first weekly use and on changes. Ask before updating it and offer a monthly course review. Protect manual edits, grades and previously used forms. Verify the materials issued for each sitting before marking. Pause only the affected work if evidence is uncertain.

Use the same activity ID for the reusable brief, private course planning (allocations, dates and order) and assessment (evidence and results). Keep planning and assessment out of the catalogue and map. Review personal data before promotion.

Use student submissions only for the authorised assessment. Keep original downloads separate. Use only the Moodle workbook headers and a separate official roster. Keep one cumulative CSV and a single current folder per assignment. Regrade from scratch, replacing earlier results after validation unless explicitly instructed otherwise. Exclude submissions, grades and individual feedback from the teaching catalogue, searches and wiki, including when following links.

Invoke a writing skill only when the teacher expressly requests the style for that text or the course. For “in plain technical English”, load `ingles-tecnico-claro-redaccion`. For “in plain Spanish”, load `espanol-conciso-redaccion`. For a combined request, load the writing skill alongside the main task skill. Choosing a language alone does not select a style. Invoke `proyecto-docente-ayuda` for questions about using the plugin and choosing the next step. If undecided, ask whether to create a course map covering all eligible teaching materials. Respect exclusions. Start at index.md, follow relevant pages and consult originals when needed. Cite authorised sources. After any skill uses the map, follow wiki_mode in proyecto-docente.json (default cumulative). Queue only verifiable teaching improvements in management for batch review. In manual mode ask about each change. In automatic mode incorporate only verified, unambiguous improvements.

Use subagents when the host supports them and work can be split independently. Share only necessary data. The lead agent reviews and integrates results and is the only agent to consolidate the Moodle sheet. Ask before switching to a simpler model and respect the teacher's choice for the batch. Keep solutions and full rubrics for the teacher. Preserve quiz models, the manifest and frozen question banks. Consult the teacher about conflicts before changing existing instructions.""", p.END_MARKER])
    text = "\n".join(lines)
    if config.get("naming"):
        text = text.replace("- Student submissions: ", "- Assessments: ").replace(
            "one cumulative CSV", "one cumulative CSV at the assessments root")
        text = text.replace(p.END_MARKER, "Use lowercase ASCII names with hyphens for new files and folders. Keep original names. For numbered activities with titles, include the type, two-digit number and short title in the folder name.\n" + p.END_MARKER)
    return text


def _adoption(old):
    config = defaults()
    config["spaces"] = {"sources": ["fuentes"], "generated": ["materiales_generados"],
                        "submissions": ["resultados"]}
    # Conservar las fuentes extra que sí fueron seleccionadas expresamente.
    for path in old["sources"]["include"]:
        if not any(under(path, r) for values in config["spaces"].values() for r in values):
            if reserved(path) or (old["map"] and under(path, old["map"])):
                continue
            existing = config["spaces"]["sources"]
            existing[:] = [r for r in existing if not under(r, path)]
            existing.append(path)
    config["sources"] = copy.deepcopy(old["sources"])
    config["adopted_from"] = p.CONFIG_V3
    config["map"] = old["map"]
    if old["map"]:
        config["adopted_map"] = old["map"]
    config["adoption_review"] = [r for r in config["sources"]["include"]
                                 if not any(under(r, base) for base in config["spaces"]["sources"])]
    config["sources"]["include"] = [r for r in config["sources"]["include"]
                                    if r not in config["adoption_review"]]
    return config


def _pending(root, reason, **detail):
    return {"status": "pending_approval", "root": str(root), "created": [], "updated": [],
            "would_create": [], "would_update": [], "proposals": [{"reason": reason, **detail}],
            "wiki_created": False, "warnings": []}


def initialize(root, *, spaces, notes, include, exclude, dry_run, adopt_v3, language=None,
               output_language=None, portable=False, wiki_mode=None, layout_language=None, layout_mode=None):
    root = p._root(root)
    control = p.project_config_path(root)
    previous = p.load_project(root) if control or p._implicit_v4(root) else None
    v3 = previous is not None and previous["structure"] == "curso-v3"
    config = copy.deepcopy(previous) if previous else defaults(language)
    if layout_language is not None:
        p.supported_language(layout_language)
        if not portable:
            raise ValueError("--layout-language requires --portable / El idioma de carpetas requiere --portable.")
        if previous and previous.get("naming", {}).get("language") != layout_language:
            raise ValueError("Layout change requires migration / Cambiar el idioma de las carpetas requiere una migración.")
    if portable:
        if previous is not None and not previous.get("naming"):
            raise ValueError("Use the existing course settings or agree a migration / Conserva la configuración existente o acuerda una migración.")
        if previous is None:
            config["naming"] = {"language": layout_language or language or "es", "charset": "ascii",
                                "style": "kebab-case", "numbered_roots": True}
    if v3:
        config = _adoption(previous)
    for purpose, value in (("conversation", language), ("materials", output_language)):
        if value is not None:
            config.setdefault("languages", {})[purpose] = p.supported_language(value)
    language = p.configured_language(config, "conversation")
    english = language == "en"
    if v3 and not adopt_v3:
        return _pending(root, "Confirm adoption of the existing course before writing." if english else
                        "Propuesta de adopción de curso-v3; confirmar antes de escribir.",
                        spaces=config["spaces"], sources=config["sources"],
                        review=config["adoption_review"], map=config["map"])
    if spaces is not None:
        if not isinstance(spaces, dict):
            raise ValueError(diagnostic("spaces debe ser un objeto con las carpetas asignadas."))
        assigned = copy.deepcopy(spaces)
        if "notes" in config["spaces"]:
            assigned.setdefault("notes", config["spaces"]["notes"])
        config["spaces"] = assigned
    if notes is not None:
        if notes is True:
            notes = next(iter(config["spaces"].get("notes", [])), "Course notes" if english else p.DEFAULT_NOTES_DIR)
            if config.get("naming") and "notes" not in config["spaces"]:
                from .portable import layout
                notes = layout(config["naming"]["language"])[4]
        relative = p._relative(notes, label="notes")
        assigned_notes = p._paths(config["spaces"].get("notes", []), "notes")
        if relative not in assigned_notes:
            assigned_notes.append(relative)
        config["spaces"]["notes"] = assigned_notes
    if layout_mode is not None:
        if layout_mode == "numbered" and not config.get("naming"):
            raise ValueError("Use --portable for numbered layout / Usa --portable para el esquema numerado")
        config["layout"] = layout_mode
    if previous is None and config.get("naming"):
        from .portable import compatible_roles, layout
        lang = config["naming"]["language"]
        config.setdefault("layout", "numbered" if compatible_roles(config["spaces"], lang) else "custom")
        if config["layout"] == "numbered":
            config["spaces"].setdefault("notes", [layout(lang)[4]])
    if previous is None and root.is_dir() and spaces is None:
        allowed = {i for values in config["spaces"].values() for i in values}
        allowed.update({"AGENTS.md", "LEEME.md", "README.md", *p.IGNORED_FILENAMES})
        # Mostrar nombres de primer nivel. El agente clasifica después, con el docente.
        entries = sorted(item.name for item in root.iterdir() if item.name not in allowed and not reserved(item.name))
        if entries:
            return _pending(root, "Choose how to use the existing folders before setting up the course." if english else
                            "Asignar las carpetas existentes a los tres espacios antes de preparar el curso.",
                            entries=entries)
    if include is not None:
        config["sources"]["selected"] = True
        config["sources"]["include"] = include
    if exclude is not None:
        config["sources"]["exclude"] = exclude
    if wiki_mode is not None:
        config["wiki_mode"] = wiki_mode
    config = validate_config(root, config)
    if portable and spaces is not None:
        from .portable import portable_name
        for relative in p.project_directories(config):
            current = root
            for part in PurePosixPath(relative).parts:
                current /= part
                if not current.exists() and portable_name(part) != part:
                    raise ValueError(f"Use a portable name for the new folder / Usa un nombre portable para la carpeta nueva: {relative}")
    for field, changed in (("include", include is not None), ("exclude", exclude is not None)):
        if changed or v3:
            config.setdefault("source_bindings", {})[field] = _capture(root, config, field)
    agents = p._safe_path(root, "AGENTS.md")
    if agents.exists() and not agents.is_file():
        raise ValueError(diagnostic("AGENTS.md debe ser un archivo regular."))
    block = instructions(config)
    proposal = p._proposal(agents.read_text(encoding="utf-8"), block, language=language) if agents.exists() else None
    preferred_management = p.ENGLISH_MANAGEMENT_DIR if english and previous is None else p.MANAGEMENT_DIR
    dirs = list(p.project_directories(config))
    prepare_portal = False
    if config.get("naming"):
        from .portable import empty_course, layout
        portable_paths = layout(config["naming"]["language"])
        preferred_management = portable_paths[-1]
        assessments = portable_paths[3]
        if config.get("layout") == "numbered":
            # Existing courses opt in separately. Never scan pre-existing submissions during setup.
            prepare_portal = previous is None and proposal is None and empty_course(root)
        elif (previous is None and layout_mode is None and portable and spaces is not None
              and assessments in config["spaces"]["submissions"]):
            dirs.extend(path for path in portable_paths if path.startswith(assessments + "/"))
    management = p.management_dir(root, preferred=preferred_management)
    config_path = f"{management}/{p.CONFIG_NAME}"
    managed = p._safe_path(root, config_path)
    # Si el AGENTS pertenece al docente, persistir la configuración para poder descubrirla.
    persist = managed.exists() or config != defaults() or proposal is not None
    if persist or previous is None:
        dirs.append(management)
    new = []
    for relative in dirs:
        directory = p._safe_path(root, relative)
        if not directory.exists():
            new.append(relative + "/")
        elif not directory.is_dir():
            raise ValueError(diagnostic("Colisión con un archivo: {relative}", relative=relative))
    if not agents.exists():
        new.append("AGENTS.md")
    if persist and not managed.exists():
        new.append(config_path)
    update = [config_path] if managed.is_file() and config != previous else []
    if prepare_portal:
        spanish_layout = config["naming"]["language"] == "es"
        viewer = "consultar-correcciones.html" if spanish_layout else "review-grades.html"
        new.extend([f"{management}/evaluaciones/", f"{management}/evaluaciones/registro-portal.json",
                    f"{management}/evaluaciones/consulta.html", f"{management}/evaluaciones/panel.html",
                    f"{management}/evaluaciones/nombres.js", f"{assessments}/{viewer}"])
        if sys.platform == "darwin":
            editor = "Editar correcciones.app" if spanish_layout else "Edit grades.app"
            new.append(f"{assessments}/{editor}/")
    if not dry_run:
        for d in dirs:
            if d in p.MANAGEMENT_NAMES:
                p.ensure_management_dir(root, preferred=management)
                continue
            p._safe_path(root, d).mkdir(parents=True, exist_ok=True)
        if any(not p._safe_path(root, d).is_dir() for d in dirs):
            raise ValueError("Incomplete layout / Estructura incompleta")
        if not agents.exists():
            heading = "# Teaching project instructions" if english else "# Instrucciones del proyecto docente"
            p._write_new(agents, heading + "\n\n" + block + "\n")
        if config_path in new or update:
            p._replace_config(managed, json.dumps(config, ensure_ascii=False, indent=2) + "\n")
        if prepare_portal:
            from scripts.portal import preparar
            preparar(root, lang=language)
    return {"status": "dry_run" if dry_run else "pending_approval" if proposal else "ok",
            "root": str(root), "config": config, "created": [] if dry_run else new,
            "updated": [] if dry_run else update, "would_create": new if dry_run else [],
            "would_update": update if dry_run else [], "proposals": [proposal] if proposal else [],
            "wiki_created": False, "warnings": (["Choose the source folders for the course map." if english else "La selección de fuentes está pendiente."]
                                               if not config["sources"]["selected"] else [])}
