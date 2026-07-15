# selection_strategy.py

from typing import Protocol, Any


class SelectionStrategy(Protocol):
    name: str

    def select(
        self,
        recent_outcomes: list[int],   # latest -> oldest
        feature_stats: dict | None = None,
    ) -> dict[str, Any]:
        """
        Must return:
        {
            "selected_numbers": [1, 2, 3],
            "strategy_name": "MY_STRATEGY",
            "should_select": True,
            "reason": "..."
        }
        """
        ...


class FunctionSelectionStrategy:
    def __init__(self, name: str, fn):
        self.name = name
        self.fn = fn

    def select(
        self,
        recent_outcomes: list[int],
        feature_stats: dict | None = None,
    ) -> dict:
        try:
            return self.fn(recent_outcomes,feature_stats=feature_stats,)
        except TypeError:
            return self.fn(recent_outcomes)