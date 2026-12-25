"""Portable names and explicit setup for empty course folders."""
import argparse
import json
import re
import unicodedata

from . import project as p, spaces


def portable_name(label, extension="", *, existing=()):
    """Normalise one descriptive label. Never rename existing files."""
    parts = re.findall("[a-z0-9]+", "".join(
        c for c in unicodedata.normalize("NFKD", label.casefold()) if not unicodedata.combining(c)))
    stem = "-".join(part.zfill(2) if part.isdigit() else part for part in parts)
    if not stem or re.fullmatch("con|prn|aux|nul|com[0-9]|lpt[0-9]", stem):
        raise ValueError(label)
    suffix = extension.removeprefix(".").lower()
    if extension and not re.fullmatch("[a-z0-9]+", suffix):
        raise ValueError(extension)
    result = stem + ("." + suffix if suffix else "")
    if len(result) > 255 or any(result == name.casefold() for name in existing):
        raise ValueError(result)
    return result


def activity_name(kind, number, title, *, existing=()):
    """Build the directory name from a numbered activity and its short title."""
    if not str(number).isascii() or not str(number).isdecimal():
        raise ValueError(number)
    return portable_name(f"{portable_name(kind)}-{int(number):02d}-{portable_name(title)}",
                         existing=existing)


def layout(language):
    if language == "es":
        roots = "material-docente organizacion-curso-academico material-generado-ia evaluaciones anotaciones referencias archivo"
        sources = "teoria practicas ejercicios trabajos"
        admin = "alumnado salidas-de-campo"
        categories = "practicas trabajos examenes"
        results, management = "correcciones", "gestion-del-proyecto"
    elif language == "en":
        roots = "teaching-materials course-management ai-generated-materials assessments course-notes references archive"
        sources = "theory labs exercises assignments"
        admin = "student-records field-trips"
        categories = "labs assignments exams"
        results, management = "grading", "project-management"
    else:
        raise ValueError(language)
    paths = [f"{i:02}-{name}" for i, name in enumerate(roots.split(), 1)]
    for index, names in [(0, sources), (1, admin), (3, categories)]:
        for name in names.split():
            paths.append(f"{paths[index]}/{name}")
            if index == 3:
                paths.append(f"{paths[index]}/{name}/{results}")
    return paths + [management]


def empty_course(root):
    root = p._root(root)
    return not root.exists() or (
        not p._implicit_v4(root)
        and all(item.name in {"AGENTS.md", *p.IGNORED_FILENAMES} for item in root.iterdir())
    )


def setup(root, language, *, apply=False, layout_language=None, output_language=None,
          include=None, exclude=None, wiki_mode=None):
    root = p._root(root)
    layout_language = layout_language or language
    paths = layout(layout_language)
    if p.project_config_path(root) or p._implicit_v4(root):
        previous = p.load_project(root)
        if previous.get("naming", {}).get("language") == layout_language:
            if previous.get("layout") == "numbered" or not (root / "AGENTS.md").exists():
                return p.initialize_course(root, dry_run=not apply)
            return {"status": "unchanged", "config": previous, "created": []}
        raise ValueError("Existing course / Curso existente")
    if not empty_course(root):
        raise ValueError("Expected an empty folder / Se requiere una carpeta vacía")
    return spaces.initialize(root, spaces=standard_roles(paths), notes=None, include=include,
                             exclude=exclude, wiki_mode=wiki_mode, dry_run=not apply,
                             adopt_v3=False, language=language, portable=True,
                             layout_language=layout_language, output_language=output_language)


def compatible_roles(roles, language):
    """Standard roots, including the three-role mapping used before layout was recorded."""
    expected = standard_roles(layout(language))
    return roles == expected or roles == {k: v for k, v in expected.items() if k != "notes"}


def standard_roles(paths):
    return dict(zip(("sources", "generated", "submissions", "notes"), ([paths[i]] for i in (0, 2, 3, 4))))



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("root", nargs="?")
    target.add_argument("--name")
    parser.add_argument("--language", choices=["en", "es"], default="es")
    parser.add_argument("--layout-language", choices=["en", "es"], help="Language of new folders")
    parser.add_argument("--output-language", choices=["en", "es"], help="Default language for course materials")
    parser.add_argument("--extension", default="")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if args.name is not None:
        print(portable_name(args.name, args.extension))
    else:
        report = setup(args.root, args.language, apply=args.apply,
                       layout_language=args.layout_language, output_language=args.output_language)
        print(json.dumps(report, ensure_ascii=False, indent=2))
