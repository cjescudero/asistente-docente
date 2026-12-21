"""Local handoff between a teacher's browser and the agent with visual access."""
import argparse
import json
from pathlib import Path
import sqlite3
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from docencia.manuscripts import Review, server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["serve", "pending", "reply", "export"])
    parser.add_argument("review", type=Path)
    parser.add_argument("output", nargs="?", type=Path)
    parser.add_argument("--wait", type=int, default=0, help="Seconds to wait for a request (0-300)")
    parser.add_argument("--pdf", action="store_true", help="Render the closed document as PDF")
    args = parser.parse_args()
    if args.pdf and args.command != "export":
        parser.error("--pdf requires export")
    if not 0 <= args.wait <= 300 or (args.wait and args.command != "pending"):
        parser.error("pending --wait 0..300")
    if (args.command == "export") != bool(args.output):
        parser.error("export REVIEW NEW_FOLDER")
    review = Review(args.review)
    if args.command == "serve":
        http, url = server(review)
        with http:
            print(url, flush=True)
            http.serve_forever()
    elif args.command == "pending":
        end = time.monotonic() + args.wait
        while args.wait:
            state = review.state()
            item = state["current"]
            if not item or time.monotonic() >= end:
                print(json.dumps({"pending": False, "closed": state["closed"], "done": state["done"]}))
                return
            if item["rounds"] and not item["rounds"][-1]["options"]:
                break
            time.sleep(1)
        print(json.dumps(review.pending()))
    elif args.command == "reply":
        review.change(json.loads(sys.stdin.buffer.read()), agent=True)
        print('{"proposed":true}')
    else:
        ok, info = review.export(args.output, pdf=args.pdf)
        print(json.dumps(dict(exported=True, pdf=ok, pdf_status=info)))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (ValueError, TypeError, sqlite3.Error, OSError) as exc:
        sys.exit(str(exc))
