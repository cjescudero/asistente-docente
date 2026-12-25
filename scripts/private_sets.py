"""Metadata inventory and individually approved private assessment moves."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from docencia.private_sets import apply, diagnose, preview


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("source", nargs="?")
    parser.add_argument("destination", nargs="?")
    parser.add_argument("--base")
    parser.add_argument("--approve")
    args = parser.parse_args()
    pair = args.root, args.source, args.destination
    try:
        if not any((args.source, args.destination, args.base, args.approve)):
            result = diagnose(args.root)
        elif not args.source or not args.destination:
            parser.error("Exact pair required / Se requiere el par exacto")
        elif args.approve is not None:
            result = apply(*pair, approval=args.approve, base=args.base)
        else:
            result = preview(*pair, base=args.base)
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
