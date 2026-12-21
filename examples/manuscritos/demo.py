"""Create fictional, non-identifying pixel fixtures outside the plugin."""
import argparse
import json
from pathlib import Path
import struct
import zlib


def png(path, strokes, box):
    left, top, width, height = box
    rows = [bytearray([255] * width) for _ in range(height)]
    for line in strokes:
        for (x, y), (a, b) in zip(line, line[1:]):
            steps = max(abs(a-x), abs(b-y), 1)
            for i in range(steps+1):
                u = x-left+round((a-x)*i/steps)
                v = y-top+round((b-y)*i/steps)
                if 2 <= u < width-2 and 2 <= v < height-2:
                    for row in rows[v-2:v+3]:
                        row[u-2:u+3] = bytes([44]*5)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data))

    header = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    pixels = b"".join(b"\0"+row for row in rows)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                     + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


def create(root, lang="es"):
    root = Path(root).resolve()
    if root.is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("Choose a new folder outside the plugin")
    root.mkdir(mode=0o700)
    strokes = [[(34,54),(78,111)], [(76,50),(32,114)], [(98,73),(142,71)], [(98,90),(143,90)],
               [(164,57),(182,49),(210,48),(193,79),(180,116)], [(177,83),(207,81)],
               [(286,53),(300,90),(324,54),(305,123),(295,132),(279,121)],
               [(341,70),(385,69)], [(340,90),(386,88)], [(410,68),(441,46),(435,115)]]
    png(root/"context.png", strokes, (0,0,490,170))
    png(root/"a.png", strokes, (152,25,76,108))
    png(root/"b.png", strokes, (397,25,74,108))
    png(root/"fig.png", [[(26,88),(96,18),(176,88),(26,88)]], (0,0,200,110))
    parts = ["x = ", dict(id="a", text="7", choices=["7", "1"], crop="a.png", context="context.png"),
             "    y = ", dict(id="b", text="1", choices=["1", "7"], crop="b.png", context="context.png"),
             "\n", {"drawing":"fig.png"}]
    heading = "1. Medidas" if lang == "es" else "1. Measurements"
    parts = [{"heading": heading}, {"equation": parts[:2]}, "    ",
             {"equation": ["y = ", parts[3]]}, "\n", parts[-1]]
    second = [{"heading": "2. Área" if lang == "es" else "2. Area"},
              {"equation": r"A=\frac{x y}{2}"}, "\n",
              {"header": True, "table": [["x", "y", "A"], ["4", "3", "6"], ["8", "2", ""]]}]
    doc = dict(language=lang, anonymized=True, pages=[dict(page=2, parts=parts), dict(page=3, parts=second)])
    (root/"revision.json").write_text(json.dumps(doc, indent=2), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder")
    parser.add_argument("--language", choices=["en", "es"], default="es")
    args = parser.parse_args()
    create(args.folder, args.language)
