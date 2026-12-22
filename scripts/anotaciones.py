"""Private assessment annotations / Anotaciones reservadas de evaluación."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from docencia.annotations import Exam, export, server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["preview", "confirm", "serve", "pdf"])
    parser.add_argument("folder", type=Path)
    parser.add_argument("argument", nargs="?", help="confirm TOKEN | pdf NEW.pdf")
    args = parser.parse_args()
    if bool(args.argument) != (args.command in ("confirm", "pdf")):
        parser.error("confirm FOLDER TOKEN | pdf FOLDER NEW.pdf")
    exam = Exam(args.folder)
    if args.command == "confirm":
        exam.state(confirm=args.argument)
    elif args.command == "pdf":
        export(exam, args.argument)
    else:
        draft = args.command == "preview"
        state = exam.state(draft=draft)
        if draft:
            print("Check positions and notes / Revisa posiciones y notas", state["token"])
        http, url = server(exam, draft)
        with http:
            print(url, flush=True)
            http.serve_forever()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (ValueError, KeyError, TypeError, ArithmeticError, OSError, ImportError) as exc:
        sys.exit(f"Review required / Revisión necesaria · {exc}")
