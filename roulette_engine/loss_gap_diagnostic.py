"""Top5 loss-gap diagnostics for roulette ranking variants.

This module is analysis-only. It does not change live predictions. The goal is
to measure whether any Top5 ranking variant can materially reduce long losing
streaks compared with the current engine ranking.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from .engine import RouletteEngine
from .input import OutcomeRecord, parse_live_csv_records
from .live_analysis import _json_default, loss_streak_stats, summarize_group
from .metadata import column_of, colour_of, dozen_of, low_high_of, odd_even_of, sectors_of, wheel_neighbours

DEFAULT_LIVE_CSV = (
    "/Users/rahkumar32/Documents/00_RAHUL_KUMAR/TECH_PERS/DEV_MZN/"
    "event_plus/outcomes/lightning_roulette_live.csv"
)


@dataclass
class VariantState:
    flags: list[int]
    loss_streak: int = 0
    missed_actuals: list[int] | None = None

    def __post_init__(self) -> None:
        if self.missed_actuals is None:
            self.missed_actuals = []


def _rank_from_scores(scores: dict[int, float]) -> list[int]:
    return [number for number, _ in sorted(scores.items(), key=lambda item: (-item[1], item[0]))]


def _current_rank(prediction: Any) -> list[int]:
    return [detail.number for detail in prediction.top(37)]


def _component_rank(prediction: Any, component: str) -> list[int]:
    return [
        detail.number
        for detail in sorted(
            prediction.scores.values(),
            key=lambda detail: (-detail.components.get(component, 0.0), detail.number),
        )
    ]


def _blend_rank(prediction: Any, weights: dict[str, float]) -> list[int]:
    scores = {}
    for number, detail in prediction.scores.items():
        scores[number] = sum(weight * detail.components.get(component, 0.0) for component, weight in weights.items())
    return _rank_from_scores(scores)


def _no_broad_pressure_rank(prediction: Any) -> list[int]:
    return _blend_rank(
        prediction,
        {
            "pattern": 0.35,
            "similar_state": 0.35,
            "hot_gap": 0.20,
            "wheel_sector_arc": 0.10,
        },
    )


def _diverse_top5_from_ranked(ranked: list[int]) -> list[int]:
    selected: list[int] = []
    seen_dozen: Counter[Any] = Counter()
    seen_column: Counter[Any] = Counter()
    seen_colour: Counter[Any] = Counter()
    seen_low_high: Counter[Any] = Counter()
    seen_sector: Counter[str] = Counter()

    def penalty(number: int) -> float:
        sectors = sectors_of(number)
        return (
            seen_dozen[dozen_of(number)] * 0.9
            + seen_column[column_of(number)] * 0.55
            + seen_colour[colour_of(number)] * 0.45
            + seen_low_high[low_high_of(number)] * 0.45
            + sum(seen_sector[sector] for sector in sectors) * 0.25
        )

    remaining = list(ranked)
    while remaining and len(selected) < 5:
        best = min(remaining, key=lambda number: (penalty(number), ranked.index(number)))
        selected.append(best)
        remaining.remove(best)
        seen_dozen[dozen_of(best)] += 1
        seen_column[column_of(best)] += 1
        seen_colour[colour_of(best)] += 1
        seen_low_high[low_high_of(best)] += 1
        for sector in sectors_of(best):
            seen_sector[sector] += 1

    for number in ranked:
        if len(selected) >= 5:
            break
        if number not in selected:
            selected.append(number)
    return selected


def _diverse_rank(prediction: Any) -> list[int]:
    ranked = _current_rank(prediction)
    top = _diverse_top5_from_ranked(ranked)
    return top + [number for number in ranked if number not in top]


def _anti_lag_rank(prediction: Any, state: VariantState) -> list[int]:
    ranked = _current_rank(prediction)
    if not state.missed_actuals:
        return ranked
    boost: dict[int, float] = {number: float(37 - idx) / 37 for idx, number in enumerate(ranked)}
    recent_misses = list(reversed(state.missed_actuals[-3:]))
    for miss_idx, actual in enumerate(recent_misses):
        boost[actual] = boost.get(actual, 0.0) + max(0.35, 0.70 - miss_idx * 0.15)
        for distance, neighbour in enumerate(wheel_neighbours(actual, 2), start=1):
            boost[neighbour] = boost.get(neighbour, 0.0) + max(0.10, 0.28 - distance * 0.03)
    return _rank_from_scores(boost)


def _streak_breaker_rank(prediction: Any, state: VariantState) -> list[int]:
    ranked = _current_rank(prediction)
    if state.loss_streak < 3 or not state.missed_actuals:
        return ranked
    top: list[int] = []
    missed_rank = _anti_lag_rank(prediction, state)
    for number in ranked[:3]:
        if number not in top:
            top.append(number)
    for number in missed_rank:
        if len(top) >= 5:
            break
        if number not in top:
            top.append(number)
    return top + [number for number in ranked if number not in top]


def _sector_balanced_rank(prediction: Any) -> list[int]:
    ranked = _current_rank(prediction)
    selected: list[int] = []
    seen_sector: Counter[str] = Counter()
    for number in ranked:
        sectors = sectors_of(number)
        if len(selected) < 5 and all(seen_sector[sector] == 0 for sector in sectors):
            selected.append(number)
            for sector in sectors:
                seen_sector[sector] += 1
    for number in ranked:
        if len(selected) >= 5:
            break
        if number not in selected:
            selected.append(number)
    return selected + [number for number in ranked if number not in selected]


Ranker = Callable[[Any, VariantState], list[int]]


def _variant_rankers() -> dict[str, Ranker]:
    return {
        "current_top5": lambda prediction, state: _current_rank(prediction),
        "diverse_top5": lambda prediction, state: _diverse_rank(prediction),
        "sector_balanced_top5": lambda prediction, state: _sector_balanced_rank(prediction),
        "anti_lag_top5": _anti_lag_rank,
        "streak_breaker_top5": _streak_breaker_rank,
        "pattern_heavy_top5": lambda prediction, state: _blend_rank(
            prediction,
            {"pattern": 0.55, "similar_state": 0.20, "state_pressure": 0.15, "hot_gap": 0.10},
        ),
        "similar_state_top5": lambda prediction, state: _component_rank(prediction, "similar_state"),
        "hot_gap_top5": lambda prediction, state: _component_rank(prediction, "hot_gap"),
        "no_broad_pressure_top5": lambda prediction, state: _no_broad_pressure_rank(prediction),
    }


def _worst_runs(rows: list[dict[str, Any]], variant: str, limit: int = 5) -> list[dict[str, Any]]:
    runs: list[dict[str, Any]] = []
    current_start: int | None = None
    current_rows: list[dict[str, Any]] = []
    for row in rows:
        hit = int(row[f"{variant}_hit"])
        if hit:
            if current_rows:
                runs.append(
                    {
                        "start_index": current_start,
                        "end_index": row["chronological_index"] - 1,
                        "length": len(current_rows),
                        "actuals": [item["actual_number"] for item in current_rows],
                    }
                )
            current_start = None
            current_rows = []
        else:
            if current_start is None:
                current_start = row["chronological_index"]
            current_rows.append(row)
    if current_rows:
        runs.append(
            {
                "start_index": current_start,
                "end_index": current_rows[-1]["chronological_index"],
                "length": len(current_rows),
                "actuals": [item["actual_number"] for item in current_rows],
            }
        )
    return sorted(runs, key=lambda item: item["length"], reverse=True)[:limit]


def _flags_summary(flags: list[int]) -> dict[str, Any]:
    return summarize_group(flags, 5)


def _search_loss_streak_schedules(
    rows: list[dict[str, Any]],
    variant_names: list[str],
    *,
    limit: int = 20,
) -> list[dict[str, Any]]:
    """Find variant-switching schedules by current loss streak bucket.

    Buckets are loss streak 0, 1, 2, 3, and 4+. The search is analysis-only and
    uses only variant hits that were already computed walk-forward.
    """
    candidates: list[tuple[int, int, float, tuple[str, ...], list[int]]] = []
    for schedule in itertools.product(variant_names, repeat=5):
        flags: list[int] = []
        streak = 0
        for row in rows:
            bucket = streak if streak < 4 else 4
            hit = int(row[f"{schedule[bucket]}_hit"])
            flags.append(hit)
            streak = 0 if hit else streak + 1
        stats = loss_streak_stats(flags)
        candidates.append(
            (
                stats["max_loss_between_two_wins"],
                stats["p95_losing_streak"],
                -sum(flags) / len(flags),
                schedule,
                flags,
            )
        )
    candidates.sort()
    rows_out = []
    for max_gap, p95, _neg_rate, schedule, flags in candidates[:limit]:
        stats = _flags_summary(flags)
        rows_out.append(
            {
                "schedule_loss_streak_0_1_2_3_4plus": list(schedule),
                "hit_rate": stats["hit_rate"],
                "max_loss_between_two_wins": max_gap,
                "p95_losing_streak": p95,
                "edge_vs_baseline": stats["edge_vs_baseline"],
                "hits": stats["hits"],
                "bets": stats["bets"],
                "loss_gap_goal_met_max_le_5": max_gap <= 5,
                "loss_gap_goal_met_p95_le_5": p95 <= 5,
            }
        )
    return rows_out


def evaluate_loss_gap_variants(
    records: list[OutcomeRecord],
    *,
    history_limit: int = 300,
    backtest_limit: int = 1000,
    warmup: int = 50,
) -> dict[str, Any]:
    numbers = [record.number for record in records]
    if len(numbers) <= warmup:
        raise ValueError(f"Need more than warmup={warmup} outcomes; found {len(numbers)}.")
    start = max(warmup, len(numbers) - backtest_limit) if backtest_limit else warmup
    engine = RouletteEngine()
    rankers = _variant_rankers()
    states = {name: VariantState(flags=[]) for name in rankers}
    rows: list[dict[str, Any]] = []

    for index in range(start, len(numbers)):
        history = numbers[max(0, index - history_limit):index] if history_limit > 0 else numbers[:index]
        actual = numbers[index]
        prediction = engine.predict(history)
        row: dict[str, Any] = {
            "chronological_index": index,
            "raw_csv_index": records[index].raw_index,
            "settled_at": records[index].settled_at.isoformat() if records[index].settled_at else None,
            "session_id": records[index].session_id,
            "source": records[index].source,
            "actual_number": actual,
        }
        for name, ranker in rankers.items():
            state = states[name]
            ranked = ranker(prediction, state)
            top5 = ranked[:5]
            hit = int(actual in top5)
            state.flags.append(hit)
            if hit:
                state.loss_streak = 0
                state.missed_actuals.clear()
            else:
                state.loss_streak += 1
                state.missed_actuals.append(actual)
                state.missed_actuals[:] = state.missed_actuals[-12:]
            row[f"{name}_top5"] = " ".join(map(str, top5))
            row[f"{name}_hit"] = hit
            row[f"{name}_loss_streak_after"] = state.loss_streak
        rows.append(row)

    summary = {}
    for name, state in states.items():
        stats = summarize_group(state.flags, 5)
        stats["loss_gap_goal_met_max_le_5"] = stats["max_loss_between_two_wins"] <= 5
        stats["loss_gap_goal_met_p95_le_5"] = stats["p95_losing_streak"] <= 5
        stats["worst_runs"] = _worst_runs(rows, name)
        summary[name] = stats

    ranked_summary = sorted(
        summary.items(),
        key=lambda item: (
            item[1]["max_loss_between_two_wins"],
            item[1]["p95_losing_streak"],
            -item[1]["hit_rate"],
        ),
    )
    schedule_search = _search_loss_streak_schedules(rows, list(rankers), limit=20)
    return {
        "evaluated": len(rows),
        "history_limit": history_limit,
        "backtest_limit": backtest_limit,
        "warmup": warmup,
        "summary": summary,
        "ranked_by_loss_gap": [name for name, _ in ranked_summary],
        "loss_streak_schedule_search": schedule_search,
        "goal_feasibility": {
            "target": "Top5 max loss gap between 3 and 5",
            "fixed_variant_goal_met": any(
                item["max_loss_between_two_wins"] <= 5 for item in summary.values()
            ),
            "schedule_goal_met": any(
                item["max_loss_between_two_wins"] <= 5 for item in schedule_search
            ),
            "best_fixed_variant": ranked_summary[0][0],
            "best_fixed_max_loss_gap": ranked_summary[0][1]["max_loss_between_two_wins"],
            "best_schedule_max_loss_gap": schedule_search[0]["max_loss_between_two_wins"]
            if schedule_search
            else None,
        },
        "rows": rows,
    }


def analyze_loss_gap_csv(
    csv_path: str | Path,
    *,
    output_dir: str | Path = "reports/top5_loss_gap_diagnostic",
    history_limit: int = 300,
    backtest_limit: int = 1000,
    warmup: int = 50,
    session_gap_minutes: int = 10,
    recent_spin_only: bool = True,
) -> dict[str, Any]:
    records = parse_live_csv_records(csv_path, top_row_is_latest=True, session_gap_minutes=session_gap_minutes)
    if recent_spin_only:
        records = [record for record in records if (record.source or "").strip() == "recent_spin"]
    result = evaluate_loss_gap_variants(
        records,
        history_limit=history_limit,
        backtest_limit=backtest_limit,
        warmup=warmup,
    )

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    rows = result.pop("rows")
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "input_file": str(csv_path),
        "recent_spin_only": recent_spin_only,
        "purpose": "Compare Top5 variants by loss-gap control before changing live engine behavior.",
        **result,
    }
    with (output_path / "prediction_log.csv").open("w", newline="", encoding="utf-8") as handle:
        fieldnames = sorted({key for row in rows for key in row})
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    (output_path / "summary.json").write_text(json.dumps(report, indent=2, default=_json_default), encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Top5 loss-gap diagnostic for roulette engine variants")
    parser.add_argument("--live-csv", default=DEFAULT_LIVE_CSV)
    parser.add_argument("--output-dir", default="reports/top5_loss_gap_diagnostic")
    parser.add_argument("--history-limit", type=int, default=300)
    parser.add_argument("--backtest-limit", type=int, default=1000)
    parser.add_argument("--warmup", type=int, default=50)
    parser.add_argument("--session-gap-minutes", type=int, default=10)
    parser.add_argument("--all-rows", action="store_true", help="Use all valid CSV rows instead of recent_spin only.")
    args = parser.parse_args()

    report = analyze_loss_gap_csv(
        args.live_csv,
        output_dir=args.output_dir,
        history_limit=args.history_limit,
        backtest_limit=args.backtest_limit,
        warmup=args.warmup,
        session_gap_minutes=args.session_gap_minutes,
        recent_spin_only=not args.all_rows,
    )
    printable = {
        "summary_json": str(Path(args.output_dir) / "summary.json"),
        "ranked_by_loss_gap": report["ranked_by_loss_gap"],
        "top_rows": [
            {
                "variant": name,
                "hit_rate": report["summary"][name]["hit_rate"],
                "max_loss_between_two_wins": report["summary"][name]["max_loss_between_two_wins"],
                "p95_losing_streak": report["summary"][name]["p95_losing_streak"],
                "edge_vs_baseline": report["summary"][name]["edge_vs_baseline"],
            }
            for name in report["ranked_by_loss_gap"][:8]
        ],
        "best_schedule": report["loss_streak_schedule_search"][0]
        if report["loss_streak_schedule_search"]
        else None,
        "goal_feasibility": report["goal_feasibility"],
    }
    print(json.dumps(printable, indent=2, default=_json_default))


if __name__ == "__main__":
    main()
