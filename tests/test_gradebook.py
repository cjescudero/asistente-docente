"""Public fixtures and checks for template-only, replaceable course grades."""
import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from openpyxl import Workbook

from docencia.grading import export_grades


class CourseGrades(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.template = self.root / "Moodle.xlsx"
        self.roster = self.root / "people.xlsx"
        self.parent = self.root / "Correcciones"
        self.full = self.parent / "Calificaciones y comentarios de todas las entregas.csv"
        self.ids = ["Nombre", "ID", "Email"]
        self.head = self.ids + ["N1", "C1", "N2", "C2", "Total"]
        self.people = [["A", "001", "a@example.org"]]
        self.xls(self.roster, [self.ids, *self.people])
        self.xls(self.template, [self.head])
        self.config = dict(schema_version=1, profile="gradebook", attempt_id="regular",
                           identifier_column="Email", identity_columns=self.ids, grade_max=10,
                           decimals=2, rounding="half_up")
        self.mark = dict(student_id="a@example.org", status="evaluated", total_points=7,
                         criteria=[dict(id="criterion", score=7, evidence=["Section 2"])],
                         justification="Evidence in section 2.", feedback="1) First.\n\n2) Second.")
        self.assessment = dict(schema_version=1, attempt_id="regular",
                               rubric=[dict(id="criterion", max_score=10, weight=100)],
                               evaluations=[self.mark])

    def xls(self, path, rows):
        book = Workbook()
        for row in rows:
            book.active.append(row)
        book.save(path)
        book.close()

    def run_book(self, n=1, use_roster=True, language="es", success=True):
        self.config.update(activity_id=str(n), activity_label=f"práctica {n}",
                           grade_column=f"N{n}", feedback_column=f"C{n}")
        self.assessment.update(activity_id=str(n))
        self.output = self.parent / f"P{n}"
        config, evaluation = self.root / "config.json", self.root / "eval.json"
        config.write_text(json.dumps(self.config))
        evaluation.write_text(json.dumps(self.assessment))
        report = export_grades(evaluation, self.template, config, self.output,
                               roster_path=self.roster if use_roster else None, language=language)
        self.assertEqual(report["status"], "ok" if success else "blocked", report["incidents"])
        if not success:
            self.assertEqual(report["outputs"], [])
        return report

    def rows(self, path):
        with Path(path).open(encoding="utf-8-sig", newline="") as stream:
            return list(csv.reader(stream, strict=True))

    def test_export_date_omitted_but_grade_and_similar_columns_preserved(self):
        date = "Última descarga de este curso"
        other = "Tarea: Última descarga de este curso (Real)"
        headers = self.head[:2] + [date] + self.head[2:] + [other]
        self.xls(self.template, [headers])
        first = self.run_book()
        full = self.rows(self.full)
        self.assertEqual(full[0], self.head + [other])
        self.assertEqual(first["gradebook"]["excluded_columns"], [date])
        self.assertEqual(self.rows(first["outputs"][1])[0], self.ids + ["N1", "C1"])
        # A previous export may still contain this metadata, blank or populated.
        full[0].append(date)
        full[1].append("1234567890")
        with self.full.open("w", encoding="utf-8-sig", newline="") as stream:
            csv.writer(stream).writerows(full)
        self.xls(self.template, [self.head + [other, "Last downloaded from this course"]])
        second = self.run_book(2)
        self.assertNotEqual(first["input_sha256"]["template_header"],
                            second["input_sha256"]["template_header"])
        updated = self.rows(self.full)
        self.assertEqual(updated[0], self.head + [other])
        self.assertEqual(updated[1][:5], full[1][:5])
        self.assertEqual(updated[1][5:7], full[1][3:5])

    def test_moodle_date_in_csv_template(self):
        self.template = self.root / "template.csv"
        with self.template.open("w", encoding="utf-8-sig", newline="") as stream:
            csv.writer(stream).writerow(self.head + ["U\u0301ltima descarga de este curso"])
        result = self.run_book()
        self.assertEqual(self.rows(self.full)[0], self.head)
        self.assertEqual(len(result["gradebook"]["excluded_columns"]), 1)

    def test_only_header_identity_and_feedback(self):
        self.xls(self.template, [self.head, ["BAD", 1, "invalid", 0, "fake", 10, "fake", 99],
                                 ["B", 2, "a@example.org", 0, "fake", 10, "fake", 99]])
        original = self.template.read_bytes()
        r = self.run_book()
        self.assertEqual(self.template.read_bytes(), original)
        self.assertEqual(self.rows(self.full), [self.head, self.people[0] +
                         ["7.00", "1) First. 2) Second.", "", "", ""]])
        self.assertEqual(self.rows(r["outputs"][1]), [self.head[:5], self.rows(self.full)[1][:5]])
        self.assertNotIn("fake", json.dumps(r))

    def test_new_columns_new_students_and_new_marking(self):
        self.run_book()
        self.head = ["Email", "N3", "C3", "C2", "N2", "Total", "Nombre", "ID", "N1", "C1"]
        self.xls(self.template, [self.head])
        self.xls(self.roster, [self.ids, ["B", "002", "b@example.org"], *self.people])
        self.run_book(3)
        self.assertEqual(self.rows(self.full)[0], self.head)
        self.assertEqual(self.rows(self.full)[1], ["b@example.org", "", "", "", "", "", "B", "002", "", ""])
        self.assertEqual(self.rows(self.full)[2][1:3], ["7.00", "1) First. 2) Second."])
        self.mark.update(feedback="New evidence", total_points=9)
        self.mark["criteria"][0]["score"] = 9
        r = self.run_book(use_roster=False)
        self.assertEqual(self.rows(self.full)[2][-2:], ["9.00", "New evidence"])
        self.assertEqual(self.rows(self.full)[2][1:3], ["7.00", "1) First. 2) Second."])
        self.assertEqual(len(list(self.output.iterdir())), 2)
        self.assertEqual(len(list(self.parent.glob("*.csv"))), 1)
        self.assertNotIn("1) First.", (self.output / "grading-report.json").read_text())
        self.assertEqual(r["audit"][0]["before"], {"grade": "", "feedback": ""})

    def test_invalid_fresh_batch_keeps_valid_files(self):
        self.run_book()
        before = {p: p.read_bytes() for p in self.parent.rglob("*") if p.is_file()}
        self.mark.update(total_points=1)
        self.run_book(success=False)
        self.assertEqual(before, {p: p.read_bytes() for p in self.parent.rglob("*") if p.is_file()})

    def test_losses_or_duplicate_ids_block(self):
        self.run_book()
        data = self.full.read_bytes()
        self.xls(self.template, [self.ids + ["N2", "C2"]])
        self.run_book(2, success=False)
        self.xls(self.template, [self.head])
        for people in [[*self.people, *self.people], [["Z", "004", "a@example.org"]]]:
            self.xls(self.roster, [self.ids, *people])
            self.run_book(2, success=False)
        self.assertEqual(self.full.read_bytes(), data)

    def test_no_gradebook_as_roster_or_blank_fallback(self):
        self.run_book(use_roster=False, success=False)
        self.roster = self.template
        self.run_book(success=False)
        self.assertFalse(self.full.exists())

    def test_english_csv_roster_and_format(self):
        self.roster = self.root / "people.csv"
        self.roster.write_text("Nombre,ID,Email\nA,001,a@example.org\n")
        report = self.run_book(language="en")
        self.assertEqual(Path(report["outputs"][0]).name, "Grades and feedback for all assignments.csv")
        self.assertEqual(self.rows(report["outputs"][1])[1][1], "001")

    def test_rollback_on_write_error(self):
        self.run_book()
        before = {p: p.read_bytes() for p in self.parent.rglob("*") if p.is_file()}
        import os
        replace = os.replace
        def fail_second(src, dest):
            if dest.name == self.full.name:
                raise OSError("test")
            replace(src, dest)
        self.mark["feedback"] = "Should roll back"
        with patch("docencia.gradebook.os.replace", side_effect=fail_second):
            self.run_book(success=False)
        self.assertEqual(before, {p: p.read_bytes() for p in self.parent.rglob("*") if p.is_file()})

    def test_existing_verified_extract_can_be_replaced(self):
        self.run_book()
        (self.output / "grading-report.json").unlink()
        self.mark["feedback"] = "Replacement."
        self.run_book()
        self.assertEqual(self.rows(self.full)[1][4], "Replacement.")

    def test_duplicate_assignment_folder_is_blocked(self):
        self.run_book()
        self.output.rename(self.parent / "Other name")
        self.run_book(success=False)
        self.assertFalse(self.output.exists())

    def test_folder_rename_keeps_one_gradebook_and_previous_marks(self):
        self.run_book()
        previous = self.parent.rename(self.root / "Corrección")
        original = (previous / self.full.name).read_bytes()
        self.run_book(2, success=False)
        self.assertFalse(self.parent.exists())
        self.assertEqual((previous / self.full.name).read_bytes(), original)
        previous.rename(self.parent)
        self.mark.update(total_points=8, feedback="Another assignment.")
        self.mark["criteria"][0]["score"] = 8
        self.run_book(2)
        self.assertEqual(self.rows(self.full)[1][3:7],
                         ["7.00", "1) First. 2) Second.", "8.00", "Another assignment."])
        self.parent = previous
        self.run_book(success=False)
        self.assertFalse(previous.exists())

    def test_configured_course_and_official_roster_outside_submissions(self):
        from docencia.project import initialize_course
        course = self.root / "course"
        initialize_course(course, spaces={"sources": ["Material"], "generated": ["Work"],
                                          "submissions": ["Entregas"]}, include=["Material"])
        target = course / "Entregas" / "template.xlsx"
        self.template.rename(target)
        self.template = target
        self.roster = course / "students.xlsx"
        self.xls(self.roster, [self.ids, *self.people])
        self.parent = course / "Entregas" / "Correcciones"
        self.run_book()
        self.assertTrue((self.parent / self.full.name).exists())

    def test_incomplete_coverage_cannot_erase_a_prior_grade(self):
        self.run_book()
        before = self.full.read_bytes()
        self.xls(self.roster, [self.ids, *self.people, ["B", "002", "b@example.org"]])
        self.mark["student_id"] = "b@example.org"
        self.run_book(success=False)
        self.assertEqual(self.full.read_bytes(), before)
