from dataclasses import dataclass
from collections import Counter


@dataclass
class SpinGroup:
    group_name: str
    source: str
    start_settled_at: str
    end_settled_at: str
    rows: list[dict]


@dataclass
class WinEvent:
    selection_group: str
    selected_numbers: list[int]
    winning_number: int
    losses_before_win: int


@dataclass
class SelectionResult:
    selection_group: str
    selected_numbers: list[int]

    spin_attempts: int
    successful_predictions: int
    missed_spin_attempts: int
    prediction_success_rate: float

    baseline_hit_rate: float
    edge_vs_baseline: float

    avg_losses_before_win: float
    median_losses_before_win: int | None
    p75_losses_before_win: int | None
    p90_losses_before_win: int | None
    p95_losses_before_win: int | None
    longest_losses_before_win: int

    resolved_within_8_count: int
    resolved_within_8_pct: float
    baseline_within_8_pct: float
    edge_within_8_vs_baseline: float

    resolved_within_10_pct: float
    losses_before_win_distribution: Counter


@dataclass
class AnalysisResult:
    group_name: str
    source: str
    start_settled_at: str
    end_settled_at: str

    spins: int
    prediction_signals: int
    spin_attempts_evaluated: int
    successful_predictions: int
    missed_spin_attempts: int
    prediction_success_rate: float

    avg_spins_until_hit: float
    avg_losses_before_win: float

    longest_losses_before_win: int
    longest_delay_selection_group: str | None
    longest_delay_numbers: list[int]

    losses_before_win_distribution: Counter
    selection_results: list[SelectionResult]
    win_events: list[WinEvent]

    best_selection: SelectionResult | None
    risky_selection: SelectionResult | None