from collections import Counter, defaultdict, deque

from models import AnalysisResult, SpinGroup, SelectionResult, WinEvent
from strategy_utils import (
    baseline_hit_rate,
    baseline_win_within_losses,
    pct,
    percentile,
    select_numbers_after_recent_outcome_v8,
)
from selection_strategy import FunctionSelectionStrategy, SelectionStrategy


class TerminalAnalysisEngine:
    DEFAULT_STRATEGY_NAME = "TRANSITION_FEATURE_FILTER_V8"

    def __init__(self, strategy: SelectionStrategy | None = None):
        self.feature_stats: dict = {}
        self.strategy = strategy or FunctionSelectionStrategy(
            name=self.DEFAULT_STRATEGY_NAME,
            fn=select_numbers_after_recent_outcome_v8,
        )

    def analyse_group(self, group: SpinGroup) -> AnalysisResult:
        result = self._analyse_group_internal(group, self.feature_stats)
        self._merge_feature_stats(result)
        return result

    def _analyse_group_internal(self,group: SpinGroup,feature_stats: dict,) -> AnalysisResult:
        spins = [row["number"] for row in group.rows]

        recent_outcomes = deque(maxlen=13)

        numbers_to_select: list[int] = []
        active_selection_group: str | None = None
        active_selection_key: str | None = None

        current_losses_before_win = 0

        prediction_signals = 0
        spin_attempts_evaluated = 0
        successful_predictions = 0
        missed_spin_attempts = 0
        skipped_signals = 0

        longest_losses_before_win = 0
        longest_delay_selection_group = None
        longest_delay_numbers = []

        losses_before_win_distribution = Counter()

        selection_spin_attempts = Counter()
        selection_successes = Counter()
        selection_misses = Counter()
        selection_losses_distribution = defaultdict(Counter)
        selection_numbers_by_key = {}
        selection_group_by_key = {}

        selection_resolved_within_8 = Counter()
        selection_resolved_within_10 = Counter()

        win_events: list[WinEvent] = []

        for current_outcome in spins:
            print(f"CURRENT outcome {current_outcome}")
            recent_outcomes.append(current_outcome)

            if len(recent_outcomes) < 2:
                continue

            if active_selection_key is not None and numbers_to_select:
                spin_attempts_evaluated += 1
                selection_spin_attempts[active_selection_key] += 1

                if current_outcome in numbers_to_select:
                    successful_predictions += 1
                    selection_successes[active_selection_key] += 1

                    losses_before_win_distribution[current_losses_before_win] += 1
                    selection_losses_distribution[active_selection_key][current_losses_before_win] += 1

                    if current_losses_before_win <= 8:
                        selection_resolved_within_8[active_selection_key] += 1

                    if current_losses_before_win <= 10:
                        selection_resolved_within_10[active_selection_key] += 1

                    win_events.append(WinEvent(selection_group=active_selection_group or "UNKNOWN",selected_numbers=numbers_to_select.copy(),winning_number=current_outcome,losses_before_win=current_losses_before_win,))

                    print(f"WIN | Group={group.group_name} | "
                        f"Selection={active_selection_group} | "
                        f"WinningNumber={current_outcome} | "
                        f"SelectedNumbers={numbers_to_select} | "
                        f"LossesBeforeWin={current_losses_before_win}")

                    current_losses_before_win = 0
                    numbers_to_select = []
                    active_selection_group = None
                    active_selection_key = None

                else:
                    missed_spin_attempts += 1
                    selection_misses[active_selection_key] += 1
                    current_losses_before_win += 1

                    if current_losses_before_win > longest_losses_before_win:
                        longest_losses_before_win = current_losses_before_win
                        longest_delay_selection_group = active_selection_group
                        longest_delay_numbers = numbers_to_select.copy()

                continue

            strategy_input = list(reversed(recent_outcomes))

            result = self.strategy.select(recent_outcomes=strategy_input,feature_stats=feature_stats,)

            print(f"CURRENT selection of bets {result}")

            if not result.get("should_select", True):
                skipped_signals += 1
                print(
                    f"SKIP | Group={group.group_name} | "
                    f"Feature={result.get('feature_key')} | "
                    f"Confidence={result.get('confidence')} | "
                    f"Quality={result.get('quality_score')} | "
                    f"Reason={result.get('skip_reason')}"
                )
                continue

            selected_numbers = result.get("selected_numbers", [])

            selected_numbers = sorted(
                {
                    n for n in selected_numbers
                    if isinstance(n, int) and 0 <= n <= 36
                }
            )

            if not selected_numbers:
                continue

            active_selection_group = result.get(
                "strategy_name",
                getattr(self.strategy, "name", self.DEFAULT_STRATEGY_NAME),
            )

            active_selection_key = self._selection_key(
                active_selection_group,
                selected_numbers,
            )

            numbers_to_select = selected_numbers

            selection_numbers_by_key[active_selection_key] = selected_numbers
            selection_group_by_key[active_selection_key] = active_selection_group

            prediction_signals += 1

        selection_results = []

        for selection_key in sorted(selection_spin_attempts):
            spin_attempts = selection_spin_attempts[selection_key]
            successes = selection_successes[selection_key]
            misses = selection_misses[selection_key]
            selected_numbers = selection_numbers_by_key[selection_key]
            selection_group = selection_group_by_key[selection_key]

            numbers_count = len(selected_numbers)

            delay_values = []
            for delay_count, times in selection_losses_distribution[selection_key].items():
                delay_values.extend([delay_count] * times)

            actual_success_rate = pct(successes, spin_attempts)
            base_hit_rate = baseline_hit_rate(numbers_count)

            actual_within_8_pct = pct(selection_resolved_within_8[selection_key],successes,)

            base_within_8_pct = baseline_win_within_losses(numbers_count=numbers_count,losses_allowed=8,)

            selection_results.append(
                SelectionResult(
                    selection_group=selection_group,
                    selected_numbers=selected_numbers,

                    spin_attempts=spin_attempts,
                    successful_predictions=successes,
                    missed_spin_attempts=misses,
                    prediction_success_rate=actual_success_rate,

                    baseline_hit_rate=base_hit_rate,
                    edge_vs_baseline=actual_success_rate - base_hit_rate,

                    avg_losses_before_win=(
                        sum(delay_values) / len(delay_values)
                        if delay_values
                        else 0
                    ),
                    median_losses_before_win=percentile(delay_values, 50),
                    p75_losses_before_win=percentile(delay_values, 75),
                    p90_losses_before_win=percentile(delay_values, 90),
                    p95_losses_before_win=percentile(delay_values, 95),
                    longest_losses_before_win=max(delay_values) if delay_values else 0,

                    resolved_within_8_count=selection_resolved_within_8[selection_key],
                    resolved_within_8_pct=actual_within_8_pct,
                    baseline_within_8_pct=base_within_8_pct,
                    edge_within_8_vs_baseline=actual_within_8_pct - base_within_8_pct,

                    resolved_within_10_pct=pct(
                        selection_resolved_within_10[selection_key],
                        successes,
                    ),

                    losses_before_win_distribution=selection_losses_distribution[selection_key],
                )
            )

        best_selection = self._get_best_selection(selection_results)
        risky_selection = self._get_risky_selection(selection_results)

        avg_spins_until_hit = (
            spin_attempts_evaluated / successful_predictions
            if successful_predictions
            else 0
        )

        avg_losses_before_win = (
            missed_spin_attempts / successful_predictions
            if successful_predictions
            else 0
        )

        print(
            f"GROUP FILTER SUMMARY | Group={group.group_name} | "
            f"Selections={prediction_signals} | Skipped={skipped_signals}"
        )

        return AnalysisResult(
            group_name=group.group_name,
            source=group.source,
            start_settled_at=group.start_settled_at,
            end_settled_at=group.end_settled_at,

            spins=len(spins),
            prediction_signals=prediction_signals,
            spin_attempts_evaluated=spin_attempts_evaluated,
            successful_predictions=successful_predictions,
            missed_spin_attempts=missed_spin_attempts,
            prediction_success_rate=pct(successful_predictions, spin_attempts_evaluated),

            avg_spins_until_hit=avg_spins_until_hit,
            avg_losses_before_win=avg_losses_before_win,

            longest_losses_before_win=longest_losses_before_win,
            longest_delay_selection_group=longest_delay_selection_group,
            longest_delay_numbers=longest_delay_numbers,

            losses_before_win_distribution=losses_before_win_distribution,
            selection_results=selection_results,
            win_events=win_events,

            best_selection=best_selection,
            risky_selection=risky_selection,
        )

    def _merge_feature_stats(self, result: AnalysisResult) -> None:
        for row in result.selection_results:
            feature_key = row.selection_group

            existing = self.feature_stats.get(feature_key)

            if not existing:
                self.feature_stats[feature_key] = {
                    "attempts": row.spin_attempts,
                    "wins": row.successful_predictions,
                    "avg_losses_before_win": row.avg_losses_before_win,
                    "p90_losses_before_win": row.p90_losses_before_win,
                    "longest_losses_before_win": row.longest_losses_before_win,
                    "resolved_within_8_pct": row.resolved_within_8_pct,
                }
                continue

            old_attempts = existing["attempts"]
            new_attempts = row.spin_attempts
            old_wins = existing["wins"]
            new_wins = row.successful_predictions

            existing["attempts"] = old_attempts + new_attempts
            existing["wins"] = old_wins + new_wins

            existing["avg_losses_before_win"] = self._weighted_avg(
                existing["avg_losses_before_win"],
                old_wins,
                row.avg_losses_before_win,
                new_wins,
            )

            existing["p90_losses_before_win"] = max(
                existing.get("p90_losses_before_win") or 0,
                row.p90_losses_before_win or 0,
            )

            existing["longest_losses_before_win"] = max(
                existing.get("longest_losses_before_win") or 0,
                row.longest_losses_before_win,
            )

            existing["resolved_within_8_pct"] = self._weighted_avg(
                existing["resolved_within_8_pct"],
                old_wins,
                row.resolved_within_8_pct,
                new_wins,
            )

    @staticmethod
    def _weighted_avg(old_value, old_weight, new_value, new_weight) -> float:
        total = old_weight + new_weight
        if total == 0:
            return 0.0
        return ((old_value * old_weight) + (new_value * new_weight)) / total

    @staticmethod
    def _selection_key(selection_group: str, selected_numbers: list[int]) -> str:
        numbers_text = ",".join(str(n) for n in selected_numbers)
        return f"{selection_group}|{numbers_text}"

    @staticmethod
    def _get_best_selection(results: list[SelectionResult]) -> SelectionResult | None:
        if not results:
            return None

        return sorted(
            results,
            key=lambda r: (
                -r.edge_within_8_vs_baseline,
                -r.resolved_within_8_pct,
                r.p90_losses_before_win if r.p90_losses_before_win is not None else 999,
                r.longest_losses_before_win,
                -r.edge_vs_baseline,
            ),
        )[0]

    @staticmethod
    def _get_risky_selection(results: list[SelectionResult]) -> SelectionResult | None:
        if not results:
            return None

        return sorted(
            results,
            key=lambda r: (
                r.edge_within_8_vs_baseline,
                r.resolved_within_8_pct,
                -(r.p90_losses_before_win if r.p90_losses_before_win is not None else 0),
                -r.longest_losses_before_win,
            ),
        )[0]