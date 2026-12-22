"""Small fictional batch built from the calibration example. No roster is needed."""
import json
from pathlib import Path
import sys


def fixture():
    batch = json.loads(Path(__file__).with_name("calibracion.json").read_text(encoding="utf-8"))
    first, second = batch["indicators"]
    batch["indicators"][second]["rationale"] = "La mejor respuesta cuantifica la diferencia sin explicar su causa."
    batch["indicators"][first]["rows"]["A"]["adjustment"] = dict(score=1,reason="Ajuste ficticio de revisión")
    batch["approved"] = {"A":True,"C":True}
    batch["exercises"] = [
        dict(label="1 · Medida",sections=[dict(label="1a · Cálculo",indicators=[first])]),
        dict(label="2 · Registro",sections=[dict(label="2a · Comparación",indicators=[second])])]
    return batch


if __name__ == "__main__":
    with Path(sys.argv[1]).open("x", encoding="utf-8") as out:
        json.dump(fixture(), out, ensure_ascii=False, indent=2)
