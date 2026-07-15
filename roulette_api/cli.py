"""CLI helper for the standalone roulette API package."""

from __future__ import annotations

import argparse
import json

from .server import run
from .service import build_prediction_response


def main() -> None:
    parser = argparse.ArgumentParser(description="Roulette historical-state candidate API tools.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    serve = subparsers.add_parser("serve", help="Start the HTTP API.")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8088)
    predict = subparsers.add_parser("predict", help="Rank candidate numbers from pasted outcomes.")
    predict.add_argument("--input", required=True, help="Comma-separated outcomes or CSV text.")
    predict.add_argument("--top-n", type=int, default=5)
    args = parser.parse_args()

    if args.command == "serve":
        run(args.host, args.port)
        return
    response = build_prediction_response({"recent_outcomes": args.input, "top_n": args.top_n})
    print(json.dumps(response, indent=2, default=str))


if __name__ == "__main__":
    main()
