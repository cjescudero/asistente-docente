from pathlib import Path
import unittest

import test_gradebook


class AssessmentPaths(unittest.TestCase):
    def fixture(self, name):
        case = test_gradebook.CourseGrades()
        case.setUp()
        self.addCleanup(case.doCleanups)
        directory = case.root / name
        directory.mkdir()
        case.template = case.template.rename(directory / case.template.name)
        return case, directory

    def test_shared_results(self):
        for root, category, other, marking, filename, language in [
            ("04-evaluaciones", "practicas", "trabajos", "correcciones", "calificaciones-y-comentarios.csv", "es"),
            ("04-assessments", "labs", "exams", "grading", "grades-and-feedback.csv", "en"),
        ]:
            with self.subTest(root=root):
                case, directory = self.fixture(root)
                case.parent = directory / category / marking
                book = directory / filename
                report = case.run_book(language=language)
                self.assertEqual(Path(report["outputs"][0]), book.resolve())
                first = case.rows(book)[1]
                case.parent = directory / other / marking
                case.run_book(2, language=language)
                second = case.rows(book)[1]
                self.assertEqual(first[:5], second[:5])
                self.assertTrue(all(second[3:7]))
                self.assertFalse((case.parent / filename).exists())

    def test_legacy_conflict(self):
        case, directory = self.fixture("04-evaluaciones")
        case.parent = directory / "practicas" / "correcciones"
        case.parent.mkdir(parents=True)
        (case.parent / case.full.name).write_text("reserved")
        case.run_book(success=False)
        self.assertFalse((directory / "calificaciones-y-comentarios.csv").exists())
