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