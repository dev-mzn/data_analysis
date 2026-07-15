"""Feature extraction for supervised roulette ML models."""

from __future__ import annotations

from collections import Counter

from roulette_engine.metadata import arcs_of, column_of, colour_of, dozen_of, low_high_of, odd_even_of
from roulette_engine.metadata import sectors_of, signed_wheel_distance, validate_number, wheel_distance


def gap_bucket(gap: int) -> str:
    if gap <= 2:
        return "0-2"
    if gap <= 5:
        return "3-5"
    if gap <= 10:
        return "6-10"
    if gap <= 20:
        return "11-20"
    return "21+"


def current_gap(history: list[int], number: int, *, end: int | None = None) -> int:
    stop = len(history) if end is None else end
    oldest_needed = max(0, stop - 22)
    for idx in range(stop - 1, oldest_needed - 1, -1):
        if history[idx] == number:
            return stop - 1 - idx
    return 21


def number_features(history: list[int], *, window: int) -> list[str]:
    """Convert recent history into categorical ML tokens.

    The label for this feature vector is the next roulette number after `history`.
    """
    return number_features_at(history, len(history), window=window)


def number_features_at(history: list[int], end: int, *, window: int) -> list[str]:
    """Extract features from history[:end] without copying the full prefix."""
    if end < window:
        raise ValueError(f"Need at least window={window} numbers to extract features.")
    recent = history[end - window:end]
    latest = recent[-1]
    tokens: list[str] = []
    for offset, number in enumerate(reversed(recent[-8:]), start=1):
        validate_number(number)
        tokens.append(f"lag{offset}:number={number}")
        tokens.append(f"lag{offset}:colour={colour_of(number)}")
        tokens.append(f"lag{offset}:odd_even={odd_even_of(number)}")
        tokens.append(f"lag{offset}:low_high={low_high_of(number)}")
        tokens.append(f"lag{offset}:dozen={dozen_of(number)}")
        tokens.append(f"lag{offset}:column={column_of(number)}")
    counts = Counter(recent)
    for number, count in counts.most_common(8):
        tokens.append(f"window:hot_number={number}")
        tokens.append(f"window:hot_number_count={number}:{min(count, 5)}")
    for number in range(37):
        tokens.append(f"gap:{number}={gap_bucket(current_gap(history, number, end=end))}")
    for dimension, values in {
        "colour": [colour_of(n) for n in recent],
        "odd_even": [odd_even_of(n) for n in recent],
        "low_high": [low_high_of(n) for n in recent],
        "dozen": [dozen_of(n) for n in recent],
        "column": [column_of(n) for n in recent],
    }.items():
        dist = Counter(values)
        value, count = dist.most_common(1)[0]
        tokens.append(f"pressure:{dimension}:top={value}")
        tokens.append(f"pressure:{dimension}:top_count={value}:{count}")
    for sector in sectors_of(latest):
        tokens.append(f"latest:sector={sector}")
    for arc in arcs_of(latest):
        tokens.append(f"latest:arc={arc}")
    if len(recent) >= 2:
        previous = recent[-2]
        tokens.append(f"transition:number={previous}->{latest}")
        tokens.append(f"transition:wheel_distance={wheel_distance(previous, latest)}")
        tokens.append(f"transition:signed_wheel={signed_wheel_distance(previous, latest)}")
    if len(recent) >= 4:
        shape = tuple(colour_of(number) for number in recent[-4:])
        tokens.append(f"shape:colour={shape}")
        shape = tuple(odd_even_of(number) for number in recent[-4:])
        tokens.append(f"shape:odd_even={shape}")
        shape = tuple(low_high_of(number) for number in recent[-4:])
        tokens.append(f"shape:low_high={shape}")
    return tokens
