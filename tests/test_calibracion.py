import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.calibracion import report, unique


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/calibracion.json"


class CalibrationTest(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(EXAMPLE.read_text(encoding="utf-8"), object_pairs_hook=unique)
        self.first, self.second = self.data["indicators"].values()

    def test_comparison(self):
        page = report(self.data)
        self.assertIn("A, B · Ambas vías", page)
        self.assertIn("sin encabezado", page)
        self.assertIn("B · B cuantifica", page)
        self.assertIn("Blanco confirmado", page)
        self.assertIn("<th>B</th><td>8</td><td>8</td>", page)
        self.assertIn("<th>C</th><td>0</td>", page)
        self.assertIn("<th>D</th><td>Subtotal 2</td>", page)
        self.assertIn("I2 · Contraste (4) · Falta el registro", page)
        self.assertNotIn("A, B ·", page.split("<h2>I2")[1])

    def test_no_curve_single_response(self):
        self.data["codes"] = ["D"]
        for item in (self.first, self.second):
            item["references"] = []
            item["rows"] = {"D": item["rows"]["D"]}
            item["rationale"] = "Individual rubric only"
        page = report(self.data, "en")
        self.assertEqual(page.count("No comparison"), 2)
        self.assertIn("Subtotal 2", page)
        self.first["references"] = ["D"]
        with self.assertRaises(ValueError):
            report(self.data)

    def test_mandatory_evidence(self):
        self.second["rows"]["D"]["score"] = 0
        with self.assertRaises(ValueError):
            report(self.data)
        del self.second["rows"]["D"]["score"]
        del self.second["rows"]["B"]["original"]
        with self.assertRaises(ValueError):
            report(self.data)

    def test_incomplete_or_duplicate(self):
        with self.assertRaises(ValueError):
            unique([("A", 0), ("A", 1)])
        del self.first["rows"]["B"]
        with self.assertRaises(ValueError):
            report(self.data)

    def test_invalid_reference_or_level(self):
        self.second["references"] = ["A"]
        with self.assertRaises(ValueError):
            report(self.data)
        self.second["references"] = ["B"]
        self.first["rows"]["A"]["score"] = 2
        with self.assertRaises(ValueError):
            report(self.data)

    def test_exact_and_separate(self):
        self.first["weight"], self.second["weight"] = "100/3", "200/3"
        self.first["rows"]["A"]["adjustment"] = {"score": 1, "reason": "Teacher override"}
        self.first["rows"]["A"]["answer"] = "<script>alert(1)</script>"
        page = report(self.data, "en")
        self.assertIn("<th>A</th><td>10/3</td><td>10/9</td>", page)
        self.assertIn("Teacher override", page)
        self.assertNotIn("<script>", page)
        self.assertIn("&lt;script&gt;", page)

    def test_cli_writes_only_private_report(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "review.html"
            cmd = [sys.executable, "-S", str(ROOT / "scripts/calibracion.py"),
                   str(EXAMPLE), str(target), "--language", "en"]
            subprocess.run(cmd, check=True, cwd=folder)
            self.assertEqual(list(Path(folder).iterdir()), [target])
            self.assertIn("Private calibration", target.read_text(encoding="utf-8"))
            self.assertNotEqual(subprocess.run(cmd, cwd=folder, capture_output=True).returncode, 0)
