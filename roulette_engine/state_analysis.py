"""State-pressure and continuation/correction analysis for roulette outcomes."""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any

from .metadata import SECTORS, all_numbers, arcs_of, build_arcs, column_of, colour_of, dozen_of
from .metadata import low_high_of, odd_even_of, sectors_of, street_of, wheel_side_of


STATE_WINDOWS = (10, 20, 30, 40, 50)
STATE_DIMENSIONS = ("dozen", "column", "street", "colour", "odd_even", "low_high", "sector", "arc", "wheel_side")


@dataclass(frozen=True)
class PressureRow:
    dimension: str
    value: Any
    window: str
    count: int
    recent_probability: float
    expected_probability: float
    pressure: float
    pressure_ratio: float
    z_score: float
    trend: str
    state: str


def expected_probabilities(arcs: dict[str, list[int]] | None = None) -> dict[str, dict[Any, float]]:
    active_arcs = arcs or build_arcs()
    return {
        "dozen": {1: 12 / 37, 2: 12 / 37, 3: 12 / 37, None: 1 / 37},
        "column": {1: 12 / 37, 2: 12 / 37, 3: 12 / 37, None: 1 / 37},
        "street": {**{i: 3 / 37 for i in range(1, 13)}, None: 1 / 37},
        "colour": {"red": 18 / 37, "black": 18 / 37, "green": 1 / 37},
        "odd_even": {"odd": 18 / 37, "even": 18 / 37, "zero": 1 / 37},
        "low_high": {"low": 18 / 37, "high": 18 / 37, "zero": 1 / 37},
        "sector": {name: len(values) / 37 for name, values in SECTORS.items()},
        "arc": {name: len(values) / 37 for name, values in active_arcs.items()},
        "wheel_side": {"left": 19 / 37, "right": 18 / 37},
    }


def values_for_number(number: int, dimension: str, arcs: dict[str, list[int]] | None = None) -> tuple[Any, ...]:
    if dimension == "dozen":
        return (dozen_of(number),)
    if dimension == "column":
        return (column_of(number),)
    if dimension == "street":
        return (street_of(number),)
    if dimension == "colour":
        return (colour_of(number),)
    if dimension == "odd_even":
        return (odd_even_of(number),)
    if dimension == "low_high":
        return (low_high_of(number),)
    if dimension == "sector":
        return sectors_of(number)
    if dimension == "arc":
        return arcs_of(number, arcs)
    if dimension == "wheel_side":
        return (wheel_side_of(number),)
    raise ValueError(f"Unknown state dimension {dimension!r}.")


def number_belongs(number: int, dimension: str, value: Any, arcs: dict[str, list[int]] | None = None) -> bool:
    return value in values_for_number(number, dimension, arcs)


def _counts(outcomes: list[int], dimension: str, arcs: dict[str, list[int]]) -> Counter[Any]:
    counts: Counter[Any] = Counter()
    for number in outcomes:
        counts.update(values_for_number(number, dimension, arcs))
    return counts


def _z_score(observed: float, expected: float, sample_size: int) -> float:
    variance = expected * (1 - expected) / sample_size if sample_size else 0.0
    if variance <= 0:
        return 0.0
    return (observed - expected) / math.sqrt(variance)


def _state_label(pressure: float, z_score: float) -> str:
    if pressure >= 0.08 or z_score >= 1.25:
        return "hot"
    if pressure >= 0.03 or z_score >= 0.65:
        return "warm"
    if pressure <= -0.08 or z_score <= -1.25:
        return "cold"
    if pressure <= -0.03 or z_score <= -0.65:
        return "cool"
    return "neutral"


def pressure_dashboard(history: list[int], arcs: dict[str, list[int]] | None = None) -> dict[str, dict[str, dict[Any, dict[str, Any]]]]:
    active_arcs = arcs or build_arcs()
    expected = expected_probabilities(active_arcs)
    dashboard: dict[str, dict[str, dict[Any, dict[str, Any]]]] = {}
    windows: list[int | str] = [window for window in STATE_WINDOWS if len(history) >= window]
    windows.append("all")
    previous_probabilities: dict[tuple[str, Any], float] = {}

    for window in windows:
        recent = history if window == "all" else history[-int(window):]
        window_key = str(window)
        dashboard[window_key] = {}
        sample_size = len(recent)
        for dimension in STATE_DIMENSIONS:
            counts = _counts(recent, dimension, active_arcs)
            dashboard[window_key][dimension] = {}
            for value, expected_probability in expected[dimension].items():
                count = counts[value]
                recent_probability = count / sample_size if sample_size else 0.0
                pressure = recent_probability - expected_probability
                ratio = recent_probability / expected_probability if expected_probability else 0.0
                z_score = _z_score(recent_probability, expected_probability, sample_size)
                previous = previous_probabilities.get((dimension, value))
                if previous is None:
                    trend = "unknown"
                elif recent_probability > previous + 0.025:
                    trend = "rising"
                elif recent_probability < previous - 0.025:
                    trend = "cooling"
                else:
                    trend = "stable"
                previous_probabilities[(dimension, value)] = recent_probability
                dashboard[window_key][dimension][value] = {
                    "count": count,
                    "recent_probability": round(recent_probability, 5),
                    "expected_probability": round(expected_probability, 5),
                    "pressure": round(pressure, 5),
                    "pressure_ratio": round(ratio, 5),
                    "z_score": round(z_score, 5),
                    "trend": trend,
                    "state": _state_label(pressure, z_score),
                }
    return dashboard


def active_pressure_rows(
    dashboard: dict[str, dict[str, dict[Any, dict[str, Any]]]],
    *,
    window: str = "20",
    min_abs_pressure: float = 0.04,
) -> list[PressureRow]:
    selected = dashboard.get(window) or dashboard.get("all") or {}
    rows: list[PressureRow] = []
    for dimension, values in selected.items():
        for value, row in values.items():
            if abs(row["pressure"]) < min_abs_pressure and row["state"] == "neutral":
                continue
            rows.append(
                PressureRow(
                    dimension=dimension,
                    value=value,
                    window=window if window in dashboard else "all",
                    count=row["count"],
                    recent_probability=row["recent_probability"],
                    expected_probability=row["expected_probability"],
                    pressure=row["pressure"],
                    pressure_ratio=row["pressure_ratio"],
                    z_score=row["z_score"],
                    trend=row["trend"],
                    state=row["state"],
                )
            )
    return sorted(rows, key=lambda item: abs(item.pressure), reverse=True)


def continuation_correction_lookup(
    history: list[int],
    current_dashboard: dict[str, dict[str, dict[Any, dict[str, Any]]]],
    arcs: dict[str, list[int]] | None = None,
    *,
    window: int = 20,
    min_sample: int = 5,
) -> dict[str, Any]:
    active_arcs = arcs or build_arcs()
    current_rows = active_pressure_rows(current_dashboard, window=str(window), min_abs_pressure=0.05)
    current_rows = [row for row in current_rows if row.dimension in {"dozen", "column", "colour", "odd_even", "low_high", "sector", "arc", "wheel_side"}][:10]
    output: dict[str, Any] = {}
    if len(history) <= window + 1:
        return output

    for row in current_rows:
        next_counts: Counter[Any] = Counter()
        continuation = 0
        correction = 0
        sample = 0
        expected = expected_probabilities(active_arcs)[row.dimension][row.value]
        rolling_counts: Counter[Any] = _counts(history[:window], row.dimension, active_arcs)
        for end in range(window, len(history)):
            observed = rolling_counts[row.value] / window
            pressure = observed - expected
            state = _state_label(pressure, _z_score(observed, expected, window))
            same_direction = (
                pressure >= 0.05
                if row.pressure > 0
                else pressure <= -0.05
            )
            similar_state = same_direction and state in {row.state, "hot", "warm", "cold", "cool"}
            if similar_state and end < len(history):
                next_number = history[end]
                next_values = values_for_number(next_number, row.dimension, active_arcs)
                sample += 1
                next_counts.update(next_values)
                if row.value in next_values:
                    continuation += 1
                else:
                    correction += 1
            if end + 1 < len(history):
                outgoing = history[end - window]
                incoming = history[end]
                rolling_counts.subtract(values_for_number(outgoing, row.dimension, active_arcs))
                rolling_counts.update(values_for_number(incoming, row.dimension, active_arcs))
        if sample < min_sample:
            continue
        output[f"{row.dimension}:{row.value}"] = {
            "dimension": row.dimension,
            "value": row.value,
            "current_pressure": row.pressure,
            "current_state": row.state,
            "current_trend": row.trend,
            "sample_size": sample,
            "continuation_probability": round(continuation / sample, 5),
            "correction_probability": round(correction / sample, 5),
            "next_value_distribution": dict(next_counts),
        }
    return output


def score_state_pressure(
    history: list[int],
    arcs: dict[str, list[int]] | None = None,
    *,
    window: int = 20,
) -> tuple[dict[int, float], dict[int, list[str]], dict[str, Any], dict[str, Any]]:
    active_arcs = arcs or build_arcs()
    dashboard = pressure_dashboard(history, active_arcs)
    lookup = continuation_correction_lookup(history, dashboard, active_arcs, window=window)
    scores = {number: 0.0 for number in all_numbers()}
    notes: dict[int, list[str]] = defaultdict(list)

    for key, row in lookup.items():
        dimension = row["dimension"]
        value = row["value"]
        sample = row["sample_size"]
        sample_weight = min(1.0, sample / 30)
        continuation_probability = row["continuation_probability"]
        correction_probability = row["correction_probability"]
        if continuation_probability > correction_probability:
            strength = (continuation_probability - correction_probability) * sample_weight
            mode = "continuation"
            for number in all_numbers():
                if number_belongs(number, dimension, value, active_arcs):
                    scores[number] += strength
                    notes[number].append(f"state {mode} support from {key} in {sample} samples")
        elif correction_probability > continuation_probability:
            strength = (correction_probability - continuation_probability) * sample_weight * 0.65
            mode = "correction"
            for number in all_numbers():
                if not number_belongs(number, dimension, value, active_arcs):
                    scores[number] += strength
                    notes[number].append(f"state {mode} support away from {key} in {sample} samples")

    # Add a small diagnostic-only pressure support so the layer is never purely empty.
    for row in active_pressure_rows(dashboard, window=str(window), min_abs_pressure=0.07)[:8]:
        if row.pressure <= 0:
            continue
        for number in all_numbers():
            if number_belongs(number, row.dimension, row.value, active_arcs):
                scores[number] += min(0.08, row.pressure * 0.25)
                notes[number].append(f"state pressure {row.dimension}={row.value} is {row.state}/{row.trend}")

    return scores, notes, dashboard, lookup
