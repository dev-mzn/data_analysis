"""Symbolic pattern extraction and historical pattern matching."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Any, Iterable

from .metadata import arcs_of, column_of, colour_of, dozen_of, low_high_of, odd_even_of
from .metadata import sectors_of, signed_wheel_distance, street_of, wheel_distance, wheel_neighbours, wheel_side_of


PATTERN_DIMENSIONS = (
    "number", "colour", "odd_even", "low_high", "dozen", "column", "street",
    "sector", "custom_arc", "wheel_side",
)


@dataclass(frozen=True)
class Pattern:
    dimension: str
    length: int
    pattern_type: str
    values: tuple[Any, ...]

    @property
    def key(self) -> tuple[str, int, str, tuple[Any, ...]]:
        return (self.dimension, self.length, self.pattern_type, self.values)


def symbolic_value(number: int, dimension: str, arcs: dict[str, list[int]] | None = None) -> Any:
    if dimension == "number":
        return number
    if dimension == "colour":
        return colour_of(number)
    if dimension == "odd_even":
        return odd_even_of(number)
    if dimension == "low_high":
        return low_high_of(number)
    if dimension == "dozen":
        return dozen_of(number)
    if dimension == "column":
        return column_of(number)
    if dimension == "street":
        return street_of(number)
    if dimension == "sector":
        sectors = sectors_of(number)
        return sectors[0] if sectors else None
    if dimension == "custom_arc":
        arcs_hit = arcs_of(number, arcs)
        return arcs_hit[0] if arcs_hit else None
    if dimension == "wheel_side":
        return wheel_side_of(number)
    raise ValueError(f"Unknown pattern dimension {dimension!r}.")


def _generic_shape(values: tuple[Any, ...]) -> str | None:
    labels: dict[Any, str] = {}
    next_label = ord("A")
    shape = []
    for value in values:
        if value not in labels:
            labels[value] = chr(next_label)
            next_label += 1
        shape.append(labels[value])
    shape_text = "".join(shape)
    return shape_text if shape_text in {"ABA", "ABAB", "AABB", "AAAB", "ABBB", "AAAA", "BBBB", "AABA", "ABBA", "ABCA"} else None


def classify_sequence(values: Iterable[Any], numbers: Iterable[int] | None = None) -> set[str]:
    vals = tuple(values)
    nums = tuple(numbers or [])
    patterns: set[str] = set()
    shape = _generic_shape(vals)
    if shape:
        patterns.add(shape)
    if len(set(vals)) == 1:
        patterns.add("exact repeat")
        patterns.add("compression")
    if len(vals) >= 3 and vals[0] == vals[-1] and vals[0] != vals[1]:
        patterns.add("repeat-break-return")
    if len(set(vals)) == len(vals):
        patterns.add("expansion")
    if nums and len(nums) == len(vals):
        deltas = [b - a for a, b in zip(nums, nums[1:])]
        if deltas and all(delta > 0 for delta in deltas):
            patterns.add("numeric increasing")
            patterns.add("increasing numeric rhythm")
        if deltas and all(delta < 0 for delta in deltas):
            patterns.add("numeric decreasing")
            patterns.add("decreasing numeric rhythm")
        if len(set(deltas)) == 1:
            patterns.add("arithmetic delta pattern")
        if len(nums) >= 2 and all(wheel_distance(a, b) <= 2 for a, b in zip(nums, nums[1:])):
            patterns.add("wheel-neighbour drift")
    return patterns


def detect_patterns(outcomes: list[int], arcs: dict[str, list[int]] | None = None, lengths: tuple[int, ...] = (3, 4, 5)) -> list[Pattern]:
    found: list[Pattern] = []
    for length in lengths:
        if len(outcomes) < length:
            continue
        window = outcomes[-length:]
        for dimension in PATTERN_DIMENSIONS:
            values = tuple(symbolic_value(number, dimension, arcs) for number in window)
            numeric_source = window if dimension == "number" else None
            for pattern_type in classify_sequence(values, numeric_source):
                found.append(Pattern(dimension, length, pattern_type, values))
            if dimension == "sector" and len(set(values)) == 1:
                found.append(Pattern(dimension, length, "sector persistence", values))
            if dimension == "sector" and len(set(values)) > 1:
                found.append(Pattern(dimension, length, "sector rotation", values))
            if dimension == "custom_arc" and len(set(values)) == 1:
                found.append(Pattern(dimension, length, "arc persistence", values))
            if dimension == "custom_arc" and len(set(values)) > 1:
                found.append(Pattern(dimension, length, "arc rotation", values))
            if dimension == "colour" and len(set(values)) == 1:
                found.append(Pattern(dimension, length, "colour persistence", values))
            if dimension == "colour" and len(values) >= 3 and all(a != b for a, b in zip(values, values[1:])):
                found.append(Pattern(dimension, length, "colour alternation", values))
            if dimension == "odd_even" and len(values) >= 3 and all(a != b for a, b in zip(values, values[1:])):
                found.append(Pattern(dimension, length, "odd/even alternation", values))
            if dimension == "low_high" and len(values) >= 3 and all(a != b for a, b in zip(values, values[1:])):
                found.append(Pattern(dimension, length, "low/high alternation", values))
            if dimension == "dozen" and len(set(values)) == 2:
                found.append(Pattern(dimension, length, "dozen oscillation", values))
            if dimension == "column" and len(set(values)) >= min(3, length):
                found.append(Pattern(dimension, length, "column rotation", values))
            if dimension == "street" and len(values) >= 3 and values[-1] not in values[:-1]:
                found.append(Pattern(dimension, length, "street escape", values))
    return found


def historical_pattern_next_distribution(
    history: list[int],
    pattern: Pattern,
    arcs: dict[str, list[int]] | None = None,
) -> Counter[int]:
    dist: Counter[int] = Counter()
    length = pattern.length
    for end in range(length, len(history)):
        candidate = history[end - length:end]
        values = tuple(symbolic_value(number, pattern.dimension, arcs) for number in candidate)
        if values == pattern.values:
            candidate_types = classify_sequence(values, candidate)
            if pattern.pattern_type in candidate_types or pattern.pattern_type in {
                "sector persistence", "sector rotation", "arc persistence", "arc rotation",
                "colour persistence", "colour alternation", "odd/even alternation",
                "low/high alternation", "dozen oscillation", "column rotation", "street escape",
            }:
                dist[history[end]] += 1
    return dist
