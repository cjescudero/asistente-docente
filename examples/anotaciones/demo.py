"""Generate fictional scans, rubric and decisions outside the package."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from examples.manuscritos.demo import png


def create(root, lang="es", dense=False):
    root = Path(root).resolve()
    if root.is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("Choose a new folder outside the plugin")
    root.mkdir(mode=0o700)
    def write(name, data):
        (root/name).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    n = 20 if dense else 1
    strokes = [[(60,70),(99,113)],[(60,113),(99,70)],[(120,83),(161,83)],
               [(120,97),(161,97)],[(186,72),(222,72),(198,113)]]
    png(root/"p2.png", strokes, (0,0,600,800))
    shapes = [[(70,y),(130,y-20),(190,y),(70,y)] for y in range(40,40*n+1,40)]
    png(root/"p3.png", shapes, (0,0,600,840))
    png(root/"p4.png", [], (0,0,800,550))
    write("transcription.json",dict(closed=True,pages=[
        dict(page=2,parts=["x = 7"]),dict(page=3,parts=["△"*n]),dict(page=4,parts=[""])]))
    (root/"rubric.txt").write_text("I · x    II · △    III · ?",encoding="utf-8")
    pages = [dict(number=i,file=f"p{i}.png") for i in (2,3,4)]
    indicators = {}
    def row(key, status, score, weight):
        r = dict(status=status, reason="PRIVATE_REASON", evidence="PRIVATE_LOCATION")
        if score is not None:
            r["score"] = score
        indicators[key] = dict(rows={"X":r},weight=weight,max_score=2)
    row("I","evidence",1,40)
    indicators["I"]["rows"]["X"]["adjustment"] = dict(score=2,reason="PRIVATE_CHANGE")
    row("P","pending",None,10)
    row("B1","blank",0,5)
    row("B2","blank",0,5)
    def mark(keys, page, mode, note, box=None):
        return dict(criteria=keys,page=page,mode=mode,box=box,note=note,
                    locator=f"p. {page}",comment="DETAIL · "+note)
    es = lang=="es"
    marks=[mark(["I"],2,"passage","Despeje correcto" if es else "Correct solution",[.09,.08,.30,.07])]
    for i in range(n):
        k = f"II.{i+1}"
        row(k,"evidence",1 if i%2==0 else 0,40//n)
        note = "Falta la escala" if es else "Missing scale"
        marks.append(mark([k],3,"passage",note,[.11,(40*i+15)/840,.22,31/840]))
    pending=mark(["P"],3,"pending","Revisar el anexo" if es else "Check appendix")
    blank=mark(["B1","B2"],4,"blank","En blanco" if es else "Blank")
    write("annotations.json",dict(language=lang,code="X",sources=["rubric.txt"],pages=pages,exercises=[
        dict(id="1",pages=[2,3],marks=marks),
        dict(id="2",pages=[3],marks=[pending]),
        dict(id="3",pages=[4],blank_verified=True,marks=[blank])]))
    write("evaluation.json",dict(codes=["X"],grade_max=10,indicators=indicators,approved={"X":False}))


if __name__=="__main__":
    create(sys.argv[1],dense="--dense" in sys.argv)
