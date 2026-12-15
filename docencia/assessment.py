"""Resolve a single course gradebook across assessment categories."""
from .language_context import current_language

_LAYOUTS = {
    "04-evaluaciones": ("correcciones", "calificaciones-y-comentarios.csv"),
    "04-assessments": ("grading", "grades-and-feedback.csv"),
}
_LEGACY = {"Calificaciones y comentarios de todas las entregas.csv",
           "Grades and feedback for all assignments.csv"}


def assessment_paths(output, template, legacy_single):
    """Use the explicit numbered layout. Keep established individual extracts."""
    root = next((p for p in output.parents if p.name in _LAYOUTS), None)
    if root is None:
        return None
    marking, filename = _LAYOUTS[root.name]
    if output.parents[2] != root or output.parent.name != marking or template.parent != root:
        raise ValueError(f"{root.name}/<type>/{marking}/<activity> | {root.name}/{template.name}")
    full = root / filename
    names = _LEGACY | {x[1] for x in _LAYOUTS.values()}
    folders = [root]
    for child in root.iterdir():
        if child.is_dir() and not child.is_symlink():
            folders.append(child)
            folders.extend(p for p in child.iterdir() if p.name in
                           {"Correcciones", "Corrección", "Marking", "correcciones", "grading"}
                           and p.is_dir() and not p.is_symlink())
    def conflict(path):
        prefix = "Revisa el CSV existente" if current_language() == "es" else "Check existing CSV"
        raise ValueError(f"{prefix}: {path}")
    for folder in folders:
        for name in names:
            candidate = folder / name
            if candidate != full and (candidate.exists() or candidate.is_symlink()):
                conflict(candidate)
    prefix = "actividad-" if marking == "correcciones" else "activity-"
    single = output / (prefix + filename)
    if legacy_single.exists():
        if single.exists():
            conflict(legacy_single)
        single = legacy_single
    if single.is_symlink() or full.is_symlink():
        conflict(single if single.is_symlink() else full)
    return full, single
