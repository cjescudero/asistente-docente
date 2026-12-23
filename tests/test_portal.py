"""Public tests use only fictitious activities and temporary course folders."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from scripts.portal import Course, preparar, validate


class PortalTest(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=Path(d.name).resolve()/"Curso con ñ"
        self.area=self.root/"04-evaluaciones"
        self.folder=self.area/"practicas/correcciones/practica-01"
        self.folder.mkdir(parents=True)
        self.key="practicas/practica-01"
        self.c=Course(self.root)
        self.path=self.c.jsonpath(self.key)
        self.path.parent.mkdir(parents=True)
        self.row=dict(code="E1",max=8,score=6,feedback="Prueba </script>",criteria=[
            dict(id="A",max=2,score=2,evidence="Figura 1"),dict(id="B",max=2,score=1,evidence="Figura 2")])
        self.path.write_text(json.dumps(dict(rows=[self.row])),encoding="utf-8")

    def test_move_and_repeat(self):
        for _ in range(2):
            preparar(self.root)
        target=self.root.with_name("Copia del curso")
        self.root.rename(target)
        moved=Course(target)
        self.assertIn("gestion-del-proyecto",moved.home.read_text("utf-8"))
        self.assertTrue((moved.folders[self.key][0]/moved.link).is_file())
        view=(moved.folders[self.key][1]/"consulta.html").read_text("utf-8")
        self.assertNotIn(str(self.root),view)
        self.assertIn(r"Prueba \u003c/script>",view)
        self.assertNotIn("Figura 1",(moved.base/"consulta.html").read_text("utf-8"))

    def test_revision_and_failure(self):
        self.c.build()
        body=dict(self.row,id=self.key,revision=self.c.get(self.key)[1],score=8,feedback="Nueva versión")
        body['criteria'][1]['score']=2
        body['criteria'][0]['evidence']='alterada'
        rev=self.c.save(body)["revision"]
        with self.assertRaises(ValueError):
            self.c.save(body)
        self.assertEqual(self.c.get(self.key)[0]["rows"][0]["criteria"][0]["evidence"],"Figura 1")
        self.assertIn("Nueva versión",(self.path.parent/"consulta.html").read_text("utf-8"))
        with patch.object(self.c,"build",side_effect=OSError):
            self.assertIn('warning',self.c.save(dict(body,revision=rev,feedback="Cambio")))

    def test_collision_and_invalid_data(self):
        self.c.home.write_text("Personal",encoding="utf-8")
        with self.assertRaises(FileExistsError):
            preparar(self.root)
        self.assertEqual(self.c.home.read_text("utf-8"),"Personal")
        for score in [0,-1,None,9,float("nan")]:
            with self.assertRaises(ValueError):
                validate([dict(self.row,score=score)])

    def test_csv_needs_explicit_scale(self):
        folder=self.area/"trabajos/correcciones/ensayo"
        folder.mkdir(parents=True)
        (folder/"informe.md").write_text("Informe",encoding="utf-8")
        (folder/"notas.csv").write_text("ID,Nota (Real),Nota (Retroalimentación)\nxyz,7,Bien\n",encoding="utf-8")
        preparar(self.root)
        path=Course(self.root).jsonpath("trabajos/ensayo")
        self.assertFalse(path.exists())
        (path.parent/"escala.json").write_text('{"max":8}',encoding="utf-8")
        preparar(self.root)
        self.assertEqual(json.loads(path.read_bytes())["rows"][0]["score"],7)
        self.assertNotIn("xyz",path.read_text("utf-8"))
