"""Command-line interface for the roulette engine."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from roulette_engine.engine import RouletteEngine
    from roulette_engine.input import parse_csv_file, parse_outcomes
    from roulette_engine.live_analysis import analyze_live_csv_file, live_terminal
else:
    from .engine import RouletteEngine
    from .input import parse_csv_file, parse_outcomes
    from .live_analysis import analyze_live_csv_file, live_terminal


DEFAULT_LIVE_CSV = (
    "/Users/rahkumar32/Documents/00_RAHUL_KUMAR/TECH_PERS/DEV_MZN/"
    "event_plus/outcomes/lightning_roulette_live.csv"
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Dynamic Roulette State Scoring Engine")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--input", help="Comma-separated or pasted roulette outcomes, oldest first.")
    source.add_argument("--csv", help="CSV file path; only the number column is used when present.")
    source.add_argument(
        "--live-csv",
        default=None,
        help=f"Lightning roulette live CSV. Defaults to {DEFAULT_LIVE_CSV!r}.",
    )
    source.add_argument("--terminal-live", action="store_true", help="Start terminal mode for entering upcoming live numbers.")
    parser.add_argument("--oldest-row-is-latest", action="store_true", help="Reverse parsed outcomes if CSV/text is newest first.")
    parser.add_argument("--warmup", type=int, default=None, help="Run backtest with the given warmup size.")
    parser.add_argument("--seed-live-csv", help="Optional live CSV history to seed terminal live mode.")
    parser.add_argument(
        "--seed-preview",
        type=int,
        default=10,
        help="For terminal live mode, print this many latest seeded CSV outcomes at startup. Use 0 to hide.",
    )
    parser.add_argument("--no-seed", action="store_true", help="For terminal live mode, start with no CSV history.")
    parser.add_argument("--output-dir", default="reports/lightning_roulette", help="Directory for live CSV summary and logs.")
    parser.add_argument("--history-limit", type=int, default=500, help="Past spins used per live CSV prediction. Use 0 for all prior history.")
    parser.add_argument("--backtest-limit", type=int, default=5000, help="For live CSV, evaluate only the latest N predictions. Use 0 for all possible predictions.")
    parser.add_argument("--session-gap-minutes", type=int, default=10, help="Gap above this starts a new session.")
    args = parser.parse_args()

    if args.terminal_live:
        seed_path = None if args.no_seed else (args.seed_live_csv or DEFAULT_LIVE_CSV)
        live_terminal(
            seed_path,
            history_limit=args.history_limit,
            session_gap_minutes=args.session_gap_minutes,
            seed_preview=args.seed_preview,
        )
        return

    live_csv_path = args.live_csv
    if not args.input and not args.csv and not live_csv_path:
        live_csv_path = DEFAULT_LIVE_CSV

    if live_csv_path:
        report = analyze_live_csv_file(
            live_csv_path,
            output_dir=args.output_dir,
            warmup=args.warmup or 50,
            history_limit=args.history_limit,
            backtest_limit=args.backtest_limit or None,
            session_gap_minutes=args.session_gap_minutes,
        )
        print(json.dumps(report, indent=2, default=str))
        return

    latest_row_is_latest = not args.oldest_row_is_latest
    outcomes = parse_csv_file(args.csv, latest_row_is_latest=latest_row_is_latest) if args.csv else parse_outcomes(
        args.input,
        latest_row_is_latest=latest_row_is_latest,
    )
    report = RouletteEngine().report(outcomes, warmup=args.warmup)
    print(json.dumps(report, indent=2, default=str))


if __name__ == "__main__":
    main()
