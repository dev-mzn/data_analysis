"""Command-line program for training and running the roulette ML engine."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from roulette_engine.input import parse_csv_file, parse_live_csv_records

from .config import MLConfig, load_config
from .model import train_best_model
from .session import RouletteMLLiveSession


def _load_outcomes(config: MLConfig) -> list[int]:
    if config.source_format == "live_csv":
        records = parse_live_csv_records(
            config.data_file,
            top_row_is_latest=config.top_row_is_latest,
            session_gap_minutes=config.session_gap_minutes,
        )
        outcomes = [record.number for record in records]
    else:
        outcomes = parse_csv_file(config.data_file, latest_row_is_latest=config.latest_row_is_latest)
    if config.history_limit:
        outcomes = outcomes[-config.history_limit:]
    return outcomes


def _display_latest_numbers(config: MLConfig, outcomes: list[int], count: int = 10) -> list[int]:
    latest = outcomes[-count:]
    if config.source_format == "live_csv" and config.top_row_is_latest:
        return list(reversed(latest))
    return latest


def _ask_top_n() -> int:
    while True:
        raw = input("How many numbers should I predict each spin? ").strip()
        try:
            value = int(raw)
        except ValueError:
            print("Please enter a number between 1 and 37.")
            continue
        if 1 <= value <= 37:
            return value
        print("Please enter a number between 1 and 37.")


def _parse_number_list(raw: str) -> list[int]:
    return [int(token.strip()) for token in raw.split(",") if token.strip()]


def _find_anchor_index(outcomes: list[int], latest_numbers_newest_first: list[int]) -> int:
    anchor = list(reversed(latest_numbers_newest_first))
    for idx in range(len(outcomes) - len(anchor), -1, -1):
        if outcomes[idx:idx + len(anchor)] == anchor:
            return idx + len(anchor)
    raise ValueError(f"Could not find latest-number anchor {latest_numbers_newest_first!r} in configured data.")


def _validation_warning(validation_report: dict[str, object]) -> str | None:
    components = validation_report.get("components")
    if not isinstance(components, list) or not components:
        return None
    best = max((row for row in components if isinstance(row, dict)), key=lambda row: float(row.get("hit_rate", 0.0)))
    hit_rate = float(best.get("hit_rate", 0.0))
    baseline = float(best.get("baseline_hit_rate", 0.0))
    if hit_rate >= baseline:
        return None
    return (
        f"WARNING: validation hit_rate={hit_rate:.4f} is below baseline={baseline:.4f}. "
        "This top-N setting has no measured edge on the latest validation window."
    )


def _best_validation_row(validation_report: dict[str, object]) -> dict[str, object]:
    components = validation_report.get("components")
    if not isinstance(components, list) or not components:
        return {}
    return max((row for row in components if isinstance(row, dict)), key=lambda row: float(row.get("hit_rate", 0.0)))


def _validation_edge(validation_report: dict[str, object]) -> float:
    best = _best_validation_row(validation_report)
    return float(best.get("hit_rate", 0.0)) - float(best.get("baseline_hit_rate", 0.0))


def optimize_strategy(outcomes: list[int], config: MLConfig) -> tuple[object, int, dict[str, object]]:
    leaderboard = []
    best_model = None
    best_top_n = 0
    best_score: tuple[float, float, int] | None = None
    for top_n in config.optimize_top_n:
        for model_types in config.optimizer_model_sets:
            model = train_best_model(
                outcomes,
                candidate_windows=config.candidate_windows,
                model_types=model_types,
                validation_fraction=config.validation_fraction,
                validation_limit=config.validation_limit,
                smoothing=config.smoothing,
                top_n=top_n,
            )
            best_row = _best_validation_row(model.validation_report)
            hit_rate = float(best_row.get("hit_rate", 0.0))
            baseline = float(best_row.get("baseline_hit_rate", 0.0))
            edge = hit_rate - baseline
            row = {
                "top_n": top_n,
                "model_types": list(model_types),
                "hit_rate": round(hit_rate, 4),
                "baseline_hit_rate": round(baseline, 4),
                "edge": round(edge, 4),
                "validation": model.validation_report,
            }
            leaderboard.append(row)
            score = (edge, hit_rate, -top_n)
            if best_score is None or score > best_score:
                best_score = score
                best_model = model
                best_top_n = top_n
    if best_model is None:
        raise ValueError("Optimizer could not train any strategy.")
    leaderboard.sort(key=lambda row: (row["edge"], row["hit_rate"], -row["top_n"]), reverse=True)
    return best_model, best_top_n, {"leaderboard": leaderboard, "selected": leaderboard[0]}


def _print_optimizer_report(report: dict[str, object], *, limit: int = 10) -> None:
    print("Optimizer leaderboard:")
    for idx, row in enumerate(report["leaderboard"][:limit], start=1):
        print(
            f"{idx}. top_n={row['top_n']} models={row['model_types']} "
            f"hit_rate={row['hit_rate']:.4f} baseline={row['baseline_hit_rate']:.4f} edge={row['edge']:.4f}"
        )


def _load_and_describe(config_path: str) -> tuple[MLConfig, list[int]]:
    config = load_config(config_path)
    outcomes = _load_outcomes(config)
    print(f"Loaded {len(outcomes)} outcomes from {config.data_file}")
    print(f"Training order: oldest -> newest")
    if config.source_format == "live_csv" and config.top_row_is_latest:
        print("Live CSV display order: newest -> oldest, matching the top rows in the source file")
    print(f"Latest 10 picked up: {_display_latest_numbers(config, outcomes)}")
    return config, outcomes


def run_live(config_path: str, *, force: bool = False) -> None:
    config, outcomes = _load_and_describe(config_path)
    if config.auto_optimize:
        print("Optimizing prediction range and strategy...")
        model, top_n, optimizer_report = optimize_strategy(outcomes, config)
        _print_optimizer_report(optimizer_report)
        selected_edge = float(optimizer_report["selected"]["edge"])
        if config.require_positive_edge and selected_edge < config.min_edge and not force:
            print(
                f"STOP: best edge={selected_edge:.4f} is below required min_edge={config.min_edge:.4f}. "
                "Live mode will not start without --force."
            )
            return
    else:
        top_n = _ask_top_n()
        print("Training ML model and choosing best window...")
        model = train_best_model(
            outcomes,
            candidate_windows=config.candidate_windows,
            model_types=config.model_types,
            validation_fraction=config.validation_fraction,
            validation_limit=config.validation_limit,
            smoothing=config.smoothing,
            top_n=top_n,
        )
    print(f"Selected ML window: {model.window}")
    print(f"Validation: {json.dumps(model.validation_report)}")
    warning = _validation_warning(model.validation_report)
    if warning:
        print(warning)
        print("Consider increasing the prediction count, replaying recent sessions, or changing model_types before live use.")
    session = RouletteMLLiveSession(model=model, history=list(outcomes), top_n=top_n)
    response = session.start()
    print(f"Next {top_n}: {response['next_candidates']}")
    print("Enter each new spin number. Type q to quit.")
    while True:
        raw = input("New spin number: ").strip().lower()
        if raw in {"q", "quit", "exit"}:
            break
        try:
            number = int(raw)
            response = session.record_spin(number)
        except ValueError as exc:
            print(f"Invalid input: {exc}")
            continue
        result = response["result_for_new_spin"]
        score = response["session_score"]
        print(
            f"{result['outcome'].upper()} | actual={result['actual_number']} | "
            f"previous={result['previous_candidates']} | score={score['wins']}/{score['spins_checked']} | "
            f"loss_streak current={score['current_loss_streak']} max={score['max_loss_streak']} "
            f"avg={score['average_loss_streak']}"
        )
        print(f"Latest 10 picked up: {_display_latest_numbers(config, response['latest_10_numbers'])}")
        print(f"Next {top_n}: {response['next_candidates']}")


def run_replay(config_path: str, *, anchor_latest: str, spins: str, top_n: int) -> None:
    config = load_config(config_path)
    outcomes = _load_outcomes(config)
    anchor_numbers = _parse_number_list(anchor_latest)
    replay_spins = _parse_number_list(spins)
    anchor_index = _find_anchor_index(outcomes, anchor_numbers)
    history = outcomes[:anchor_index]
    print(f"Loaded {len(outcomes)} outcomes from {config.data_file}")
    print(f"Replay anchor index: {anchor_index}")
    print(f"Replay anchor latest 10: {_display_latest_numbers(config, history)}")
    print("Training ML model from data before the replay spins...")
    model = train_best_model(
        history,
        candidate_windows=config.candidate_windows,
        model_types=config.model_types,
        validation_fraction=config.validation_fraction,
        validation_limit=config.validation_limit,
        smoothing=config.smoothing,
        top_n=top_n,
    )
    print(f"Validation: {json.dumps(model.validation_report)}")
    warning = _validation_warning(model.validation_report)
    if warning:
        print(warning)
    session = RouletteMLLiveSession(model=model, history=list(history), top_n=top_n)
    session.start()
    for idx, actual in enumerate(replay_spins, start=1):
        previous = list(session.previous_candidates)
        response = session.record_spin(actual)
        result = response["result_for_new_spin"]
        print(
            f"{idx}. {result['outcome'].upper()} actual={actual} "
            f"previous={previous} next={response['next_candidates']}"
        )
    score = session.score()
    print(f"Replay score: {score['wins']}/{score['spins_checked']} hit_rate={score['hit_rate']}")


def run_optimize(config_path: str) -> None:
    config, outcomes = _load_and_describe(config_path)
    model, top_n, report = optimize_strategy(outcomes, config)
    _print_optimizer_report(report, limit=len(report["leaderboard"]))
    print(f"Selected top_n={top_n}")
    print(f"Selected validation: {json.dumps(model.validation_report)}")


def write_default_config(path: str) -> None:
    data = {
        "data_file": "outcomes.csv",
        "source_format": "csv",
        "latest_row_is_latest": True,
        "history_limit": 0,
        "candidate_windows": [10, 15, 25, 40],
        "model_types": ["adaptive_recent", "naive_bayes", "markov_transition", "random_forest"],
        "auto_optimize": False,
        "optimize_top_n": [5, 6, 8, 10, 12, 15, 18],
        "optimizer_model_sets": [["adaptive_recent"], ["markov_transition"], ["adaptive_recent", "markov_transition"]],
        "min_edge": 0.0,
        "require_positive_edge": True,
        "validation_fraction": 0.25,
        "validation_limit": 2000,
        "smoothing": 0.7,
    }
    Path(path).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Train and run the roulette ML engine.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    live = subparsers.add_parser("live", help="Train from configured file and start interactive live mode.")
    live.add_argument("--config", default="roulette_ml_config.json")
    live.add_argument("--force", action="store_true", help="Start live mode even when the optimized validation edge is below the configured threshold.")
    optimize = subparsers.add_parser("optimize", help="Optimize top-N and model strategy from the configured data.")
    optimize.add_argument("--config", default="roulette_ml_live_config.json")
    replay = subparsers.add_parser("replay", help="Replay typed spins from a known latest-number anchor.")
    replay.add_argument("--config", default="roulette_ml_live_config.json")
    replay.add_argument("--anchor-latest", required=True, help="Comma-separated latest numbers shown at session start, newest first.")
    replay.add_argument("--spins", required=True, help="Comma-separated spins typed after the anchor.")
    replay.add_argument("--top-n", type=int, default=5)
    init = subparsers.add_parser("init-config", help="Write a starter ML config file.")
    init.add_argument("--path", default="roulette_ml_config.json")
    args = parser.parse_args()

    if args.command == "init-config":
        write_default_config(args.path)
        print(f"Wrote {args.path}")
        return
    if args.command == "replay":
        run_replay(args.config, anchor_latest=args.anchor_latest, spins=args.spins, top_n=args.top_n)
        return
    if args.command == "optimize":
        run_optimize(args.config)
        return
    run_live(args.config, force=args.force)


if __name__ == "__main__":
    main()
