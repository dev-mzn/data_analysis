"""File and terminal workflows for live roulette analysis."""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median
from typing import Any

from .engine import GROUP_SIZES, RouletteEngine
from .input import OutcomeRecord, parse_live_csv_records
from .metadata import SAFETY_NOTE, validate_number


def _json_default(value: Any) -> Any:
    if isinstance(value, datetime):
        return value.isoformat()
    if hasattr(value, "__dict__"):
        return value.__dict__
    return str(value)


def loss_streak_stats(hit_flags: list[int]) -> dict[str, Any]:
    streaks: list[int] = []
    current = 0
    for hit in hit_flags:
        if hit:
            streaks.append(current)
            current = 0
        else:
            current += 1
    streaks.append(current)
    ordered = sorted(streaks)
    p95_idx = int(0.95 * (len(ordered) - 1)) if ordered else 0
    return {
        "current_losing_streak": current,
        "max_loss_between_two_wins": max(streaks) if streaks else 0,
        "average_losing_streak": round(mean(streaks), 4) if streaks else 0,
        "median_losing_streak": median(streaks) if streaks else 0,
        "p95_losing_streak": ordered[p95_idx] if ordered else 0,
        "loss_streak_distribution": dict(Counter(streaks)),
    }


def summarize_group(flags: list[int], group_size: int) -> dict[str, Any]:
    bets = len(flags)
    hits = sum(flags)
    baseline = group_size / 37
    stake = bets * group_size
    returns = hits * 36
    hit_rate = hits / bets if bets else 0
    return {
        "group_size": group_size,
        "bets": bets,
        "hits": hits,
        "misses": bets - hits,
        "hit_rate": round(hit_rate, 5),
        "theoretical_baseline": round(baseline, 5),
        "expected_hits": round(bets * baseline, 2),
        "edge_vs_baseline": round(hit_rate - baseline, 5),
        "stake": stake,
        "return": returns,
        "profit": returns - stake,
        "ROI": round((returns - stake) / stake, 5) if stake else 0,
        **loss_streak_stats(flags),
    }


def session_summary(records: list[OutcomeRecord]) -> list[dict[str, Any]]:
    grouped: dict[int, list[OutcomeRecord]] = defaultdict(list)
    for record in records:
        grouped[record.session_id or 0].append(record)
    rows = []
    for session_id, session_records in grouped.items():
        timestamps = [record.settled_at for record in session_records if record.settled_at]
        rows.append(
            {
                "session_id": session_id,
                "spins": len(session_records),
                "start_settled_at": timestamps[0].isoformat() if timestamps else None,
                "end_settled_at": timestamps[-1].isoformat() if timestamps else None,
                "date": timestamps[0].date().isoformat() if timestamps else None,
                "number_distribution": dict(Counter(record.number for record in session_records)),
            }
        )
    return rows


def data_quality_summary(records: list[OutcomeRecord]) -> dict[str, Any]:
    """Summarise ingestion without judging timestamps.

    Dates/times can repeat because of backfill behaviour in the source file, so this report
    intentionally does not use `settled_at` to detect duplicates or quality issues.
    """
    repeated_timestamps = sum(
        count - 1
        for count in Counter(record.settled_at for record in records if record.settled_at).values()
        if count > 1
    )
    return {
        "records": len(records),
        "number_column_policy": "Every valid row in the number column is kept; no dedupe is applied.",
        "repeated_timestamp_rows": repeated_timestamps,
        "date_usage": "settled_at is used only for session grouping; rows are not sorted by date.",
        "warnings": [],
    }


def run_walk_forward_log(
    records: list[OutcomeRecord],
    *,
    warmup: int,
    history_limit: int,
    backtest_limit: int | None = None,
    progress_every: int = 1000,
) -> tuple[dict[int, list[int]], list[dict[str, Any]], dict[int, list[int]], dict[str, dict[int, list[int]]]]:
    engine = RouletteEngine()
    group_hits = {size: [] for size in GROUP_SIZES}
    layer_hits = {
        layer: {size: [] for size in GROUP_SIZES}
        for layer in RouletteEngine.base_weights
    }
    session_hits = defaultdict(list)
    logs: list[dict[str, Any]] = []
    outcomes = [record.number for record in records]

    start_index = warmup
    if backtest_limit and backtest_limit > 0:
        start_index = max(warmup, len(records) - backtest_limit)

    for sequence_number, index in enumerate(range(start_index, len(records)), start=1):
        if progress_every and sequence_number % progress_every == 0:
            print(f"processed {sequence_number} predictions...", file=sys.stderr)
        history_start = max(0, index - history_limit) if history_limit > 0 else 0
        history = outcomes[history_start:index]
        actual = outcomes[index]
        prediction = engine.predict(history)
        ranked = prediction.top(max(GROUP_SIZES))
        ranked_numbers = [detail.number for detail in ranked]
        row: dict[str, Any] = {
            "chronological_index": index,
            "raw_csv_index": records[index].raw_index,
            "settled_at": records[index].settled_at.isoformat() if records[index].settled_at else None,
            "session_id": records[index].session_id,
            "actual_number": actual,
            "history_start_index": history_start,
            "history_size_used": len(history),
            "top_5": " ".join(map(str, ranked_numbers[:5])),
            "top_8": " ".join(map(str, ranked_numbers[:8])),
            "top_12": " ".join(map(str, ranked_numbers[:12])),
            "top_18": " ".join(map(str, ranked_numbers[:18])),
        }
        for size in GROUP_SIZES:
            hit = int(actual in ranked_numbers[:size])
            group_hits[size].append(hit)
            if records[index].session_id is not None:
                session_hits[(records[index].session_id, size)].append(hit)
            row[f"hit_top_{size}"] = hit
        for layer in RouletteEngine.base_weights:
            layer_ranked = sorted(
                prediction.scores.values(),
                key=lambda detail: detail.components.get(layer, 0.0),
                reverse=True,
            )
            layer_numbers = [detail.number for detail in layer_ranked]
            for size in GROUP_SIZES:
                layer_hits[layer][size].append(int(actual in layer_numbers[:size]))
        for detail in ranked[:5]:
            row[f"why_{detail.number}"] = " | ".join(detail.supports[:5])
            row[f"score_{detail.number}"] = detail.final_score
        logs.append(row)
    return group_hits, logs, session_hits, layer_hits


def analyze_live_csv_file(
    csv_path: str | Path,
    *,
    output_dir: str | Path,
    warmup: int = 50,
    history_limit: int = 500,
    backtest_limit: int | None = 5000,
    session_gap_minutes: int = 10,
) -> dict[str, Any]:
    records = parse_live_csv_records(
        csv_path,
        top_row_is_latest=True,
        session_gap_minutes=session_gap_minutes,
    )
    if len(records) <= warmup:
        raise ValueError(f"Need more than warmup={warmup} cleaned records; found {len(records)}.")

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    group_hits, logs, session_hits, layer_hits = run_walk_forward_log(
        records,
        warmup=warmup,
        history_limit=history_limit,
        backtest_limit=backtest_limit,
    )
    latest_prediction = RouletteEngine().predict([record.number for record in records[-max(history_limit, warmup) :]])

    overall = {size: summarize_group(flags, size) for size, flags in group_hits.items()}
    layer_component_summary = {
        layer: {size: summarize_group(flags, size) for size, flags in by_size.items()}
        for layer, by_size in layer_hits.items()
    }
    session_rows = session_summary(records)
    per_session_per_group = []
    for (session_id, group_size), flags in sorted(session_hits.items()):
        summary = summarize_group(flags, group_size)
        summary["session_id"] = session_id
        per_session_per_group.append(summary)

    top12 = latest_prediction.top(12)
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "input_file": str(csv_path),
        "safety_note": SAFETY_NOTE,
        "cleaned_records": len(records),
        "removed_done_rows": "Rows with any field exactly equal to Done are ignored.",
        "chronology": "Source file is latest row first; engine reverses cleaned rows and walks bottom/oldest to top/latest.",
        "date_usage": "settled_at is used only for session grouping; rows are not sorted by date.",
        "data_quality": data_quality_summary(records),
        "session_gap_minutes": session_gap_minutes,
        "warmup": warmup,
        "history_limit_per_prediction": history_limit,
        "backtest_limit_latest_predictions": backtest_limit,
        "predictions_evaluated": len(logs),
        "latest_record": asdict(records[-1]),
        "session_summary": session_rows,
        "overall_backtest_summary": overall,
        "layer_component_backtest_summary": layer_component_summary,
        "per_session_backtest_summary": per_session_per_group,
        "best_group_size": max(overall, key=lambda size: (overall[size]["edge_vs_baseline"], overall[size]["ROI"])),
        "latest_top_5": [detail.number for detail in latest_prediction.top(5)],
        "latest_top_8": [detail.number for detail in latest_prediction.top(8)],
        "latest_top_12": [detail.number for detail in top12],
        "latest_candidate_explanations": {
            detail.number: {
                "final_score": detail.final_score,
                "component_scores": detail.components,
                "why_selected": detail.supports,
                "warnings": detail.warnings,
            }
            for detail in top12
        },
        "analysis_logs": {
            "prediction_log_csv": str(output_path / "prediction_log.csv"),
            "summary_json": str(output_path / "summary_report.json"),
        },
    }

    with (output_path / "prediction_log.csv").open("w", newline="", encoding="utf-8") as handle:
        fieldnames = sorted({key for row in logs for key in row})
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(logs)
    (output_path / "summary_report.json").write_text(json.dumps(report, indent=2, default=_json_default), encoding="utf-8")
    return report


def live_terminal(
    seed_csv_path: str | Path | None = None,
    *,
    history_limit: int = 500,
    session_gap_minutes: int = 10,
    seed_preview: int = 10,
) -> None:
    records = parse_live_csv_records(seed_csv_path, session_gap_minutes=session_gap_minutes) if seed_csv_path else []
    outcomes = [record.number for record in records]
    prior_ranked: list[int] | None = None
    live_hits = {5: [], 8: [], 12: []}
    print(SAFETY_NOTE)
    if seed_csv_path:
        seed_path = Path(seed_csv_path)
        print(f"Seed CSV: {seed_path}")
        print(f"Seeded with {len(outcomes)} historical outcomes from CSV.")
        preview_count = max(0, int(seed_preview))
        if preview_count:
            print_history_preview(outcomes, preview_count, label="CSV")
            if outcomes:
                print(f"Next CLI input should be outcomes after: {outcomes[-1]}")
    else:
        print("No seed CSV loaded. Live mode will build history only from entered numbers.")
    if history_limit == 0:
        print("History limit: all available outcomes.")
    else:
        print(f"History limit: latest {history_limit} outcomes.")
    print("Enter live roulette numbers 0-36. Type 'q' to quit.")
    while True:
        if outcomes:
            prediction = RouletteEngine().predict(prediction_history(outcomes, history_limit))
            prior_ranked = [detail.number for detail in prediction.top(12)]
            print("Top 5:", sorted(prior_ranked[:5]))
            print("Top 8:", sorted(prior_ranked[:8]))
            print("Top 12:", sorted(prior_ranked[:12]))
            for detail in prediction.top(5):
                why = "; ".join(detail.supports[:3]) or "combined normalized evidence"
                print(f"  {detail.number}: score={detail.final_score} why={why}")
        value = input("Next number> ").strip()
        if value.lower() in {"q", "quit", "exit"}:
            break
        try:
            actual = validate_number(int(value))
        except ValueError as exc:
            print(f"Invalid input: {exc}")
            continue
        if prior_ranked:
            for size in live_hits:
                live_hits[size].append(int(actual in prior_ranked[:size]))
            print(
                "Result:",
                f"actual={actual}",
                f"top5={'hit' if live_hits[5][-1] else 'miss'}",
                f"top8={'hit' if live_hits[8][-1] else 'miss'}",
                f"top12={'hit' if live_hits[12][-1] else 'miss'}",
            )
            print(
                "Live session hit rate:",
                ", ".join(
                    f"top{size}={sum(flags)}/{len(flags)} ({sum(flags) / len(flags):.3f})"
                    for size, flags in live_hits.items()
                    if flags
                ),
            )
            print(
                "Live loss gaps:",
                ", ".join(
                    (
                        f"top{size}=current_loss_streak:{loss_streak_stats(flags)['current_losing_streak']}, "
                        f"max_loss_gap:{loss_streak_stats(flags)['max_loss_between_two_wins']}"
                    )
                    for size, flags in live_hits.items()
                    if flags
                ),
            )
        outcomes.append(actual)
        if seed_preview:
            print_history_preview(outcomes, max(0, int(seed_preview)), label="CLI history")


def prediction_history(outcomes: list[int], history_limit: int) -> list[int]:
    """Return the prediction slice for live mode.

    `history_limit=0` means all available history. Positive values mean the latest N
    outcomes. Negative values are invalid because they make live memory ambiguous.
    """
    if history_limit < 0:
        raise ValueError("history_limit must be zero or positive.")
    if history_limit == 0:
        return list(outcomes)
    return list(outcomes[-history_limit:])


def print_history_preview(outcomes: list[int], preview_count: int, *, label: str) -> None:
    if preview_count <= 0:
        return
    latest_newest_first = list(reversed(outcomes[-preview_count:]))
    engine_tail = outcomes[-preview_count:]
    print(f"{label} latest {len(latest_newest_first)}, newest -> oldest: {latest_newest_first}")
    print(f"Engine tail {len(engine_tail)}, oldest -> newest: {engine_tail}")
