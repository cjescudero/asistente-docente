"""Bind reviewed evidence or check freshness. Never replace the original."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from docencia.evidence_links import bind, check_export, project, read, check, unique


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=["bind","check","bind-export"])
    parser.add_argument("input",type=Path)
    parser.add_argument("output",type=Path,nargs="?")
    args = parser.parse_args()
    try:
        if args.command=="check":
            check(args.output is None)
            matrix=read(args.input)
            check("transcripts" in matrix)
            pending=project(matrix,args.input)
            print(json.dumps({"pending":sorted(pending)},ensure_ascii=True))
            return int(bool(pending))
        check(args.output and args.input.resolve().parent==args.output.resolve().parent)
        data=json.loads(args.input.read_bytes(),object_pairs_hook=unique)
        if args.command=="bind":
            bind(data,args.input)
        else:
            check_export(data,args.input,seal=True)
        with args.output.open("x",encoding="utf-8") as out:
            json.dump(data,out,ensure_ascii=False,indent=2,allow_nan=False)
        return 0
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,AttributeError,IndexError) as error:
        parser.error(str(error))


if __name__=="__main__":
    sys.exit(main())
