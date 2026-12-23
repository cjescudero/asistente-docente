"""Fictional records only. The tool checks consistency, not academic merit."""
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import unittest

from examples.resumen import fixture
from scripts.calibracion import interpretation, report
from scripts.resumen import aggregate


class Interpretations(unittest.TestCase):
    def setUp(self):
        self.data = fixture()
        self.one, self.two = self.data["indicators"].values()
        self.a = self.one["rows"]["A"]
        self.b = self.one["rows"]["B"]
        self.record = dict(prompt="Calcula el caudal y expresa la unidad.",
                           reading="El dibujo del apartado siguiente utiliza mL/s, unidad admisible.",
                           decision="essential")
        self.b["interpretation"] = self.record

    def test_equivalent_method_and_distributed_evidence(self):
        before = deepcopy(self.data)
        html = report(self.data)
        self.assertIn("Esencial acreditado", html)
        self.assertIn("unidad admisible", html)
        self.assertIn("p. 2, continuación", html)
        summary, _, details = aggregate(self.data, "en", "v")
        self.assertEqual(summary["rows"][1]["cells"]["total"]["value"],8)
        self.assertIn("Essential requirements met", details["E002"]["I1 · Caudal"]["reason"])
        self.assertEqual(before, self.data)

    def test_missing_unit_requires_explicit_requirement(self):
        self.one["rows"]["D"]["interpretation"] = dict(self.record,
            decision="unmet",reading="Ninguna parte de la respuesta especifica la unidad.")
        with self.assertRaisesRegex(ValueError,"requirement"):
            report(self.data)
        self.one["rows"]["D"]["interpretation"]["requirement"]="Expresa la unidad"
        self.assertIn("Requisito incumplido",report(self.data))

    def test_rule_conflict_remains_pending(self):
        row=self.two["rows"]["D"]
        row["interpretation"]=dict(prompt="Hoja, p. 2: redondea a enteros.",
            reading="Se informa el valor entero.", decision="conflict",
            requirement="Rúbrica I2: exige dos decimales en el mismo valor.")
        self.assertIn("Conflicto obligatorio",report(self.data))
        summary,_,_=aggregate(self.data,"es","v")
        self.assertIsNone(summary["rows"][3]["cells"]["total"]["value"])
        row.update(status="evidence",score=0,original="Tabla 1")
        with self.assertRaisesRegex(ValueError,"pending"):
            report(self.data)

    def test_later_correction_and_scoped_exception(self):
        self.a["interpretation"]=dict(self.record,initial="Faltaba la unidad.",
            remedy="La defensa incorpora L/s.",exception="Se admite completar la unidad.",
            scope="Solo defensa ficticia de la fase 2.",reading="Unidad aportada en el dibujo.")
        with self.assertRaisesRegex(ValueError,"decision/score"):
            report(self.data)
        self.a["adjustment"]["score"]=3
        self.a["adjustment"]["reason"]="Excepción expresa para esta defensa."
        html=report(self.data)
        self.assertIn("Cumplimiento inicial",html)
        self.assertIn("Subsanación",html)
        self.assertEqual(html.count("Solo defensa ficticia"),1)
        del self.a["interpretation"]["scope"]
        with self.assertRaisesRegex(ValueError,"scope"):
            report(self.data)

    def test_single_case_and_literal_markup(self):
        self.record["prompt"]="Explica por qué x < y y representa <b>."
        self.assertIn("&lt;b&gt;",report(self.data))
        self.assertIn("Lectura",interpretation(self.b,Fraction(3),"es"))
        self.data["codes"]=["B"]
        self.data["approved"]={}
        for item in self.data["indicators"].values():
            item["references"]=[]
            item["rows"]={"B":item["rows"]["B"]}
        self.assertIn("Sin comparación",report(self.data))
        self.record["initial"]="Fase 1"
        with self.assertRaisesRegex(ValueError,"remedy"):
            report(self.data)

    def test_exception_can_preserve_a_lower_proposal(self):
        row = self.one["rows"]["D"]
        row["interpretation"] = dict(self.record, decision="unmet", requirement="Unidad",
            reading="Falta la unidad.", exception="Se admite el resultado sin unidad.",
            scope="Solo D en este indicador.", decision_basis="proposal")
        row["adjustment"] = dict(score=3, reason="Decisión individual")
        page = report(self.data)
        self.assertIn("Propuesta antes de la excepción", page)
        self.assertIn("Mejor puntuación 3 / 3 · A, B</strong>", page)
        _, _, details = aggregate(self.data, "en", "v")
        self.assertIn("Proposal before exception", details["E004"]["I1 · Caudal"]["reason"])
        del row["interpretation"]["scope"]
        with self.assertRaisesRegex(ValueError, "decision_basis"):
            report(self.data)

    def test_order_and_grade_preservation(self):
        root=Path(__file__).resolve().parents[1]
        flow=(root/"skills/actividades-evaluacion/SKILL.md").read_text(encoding="utf-8").split("## Flujo")[1]
        self.assertLess(flow.index("references/interpretaciones.md"),flow.index("references/calibracion.md"))
        self.assertIn("correcciones individuales",flow)
        self.assertIn("feedback y las marcas",flow)
        del self.b["interpretation"]
        self.assertEqual(interpretation(self.b,3,"es"),"")
        self.assertNotIn("Esencial acreditado",report(self.data))
