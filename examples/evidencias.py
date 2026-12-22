"""Generate fictional closed transcripts and a draft batch outside the plugin."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from examples.resumen import fixture


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def create(root):
    root = Path(root).resolve()
    if root.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Choose a new folder outside the plugin")
    root.mkdir(mode=0o700)
    data = fixture()
    data.update(activity_id="caudal", attempt_id="demo", transcripts={})
    first, second = data["indicators"].values()
    for code in data["codes"]:
        s = dict(code=code, activity_id=data["activity_id"], attempt_id=data["attempt_id"], phase="Prueba")
        file = f"doc-{code}.json"
        data["transcripts"][code] = dict(s, path=file, verified=True)
        a,b = first["rows"][code], second["rows"][code]
        parts = [a.get("answer",""),b.get("answer",""),"Otros cálculos"]
        if code=="B":
            parts[0] = "Cociente"
            parts[1] = {"equation":"6000 / 3 = 2000 mL/s"}
            parts.append(b["answer"])
        write(root/file, dict(s, closed=True, pages=[dict(page=1,parts=parts)]))
        a["links"]=[dict(kind="own",source=code,section="1",page=1,parts=[1],
                         quote=parts[0] or "[blank]",concept="Caudal",relation="Cálculo solicitado")]
        b["links"]=[dict(kind="own",source=code,section="2b",page=1,parts=[4 if code=="B" else 2],
                         quote=b["answer"],concept="Contraste",relation="Comparación con el registro")]
        if code=="B":
            a["links"].append(dict(kind="related",source=code,section="2a",page=1,parts=[2],
                concept="Conversión",quote="6000 / 3 = 2000 mL/s",
                relation="El cálculo del segundo ejercicio documenta la unidad del primero. El segundo criterio solo valora el contraste."))
    write(root/"draft.json",data)
    return data


if __name__=="__main__":
    create(sys.argv[1])
