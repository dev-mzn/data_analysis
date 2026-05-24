"""Symbolic and numeric sequence pattern detection."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Sequence

from .metadata import arcs_of, colour_of, column_of, dozen_of, low_high_of, odd_even_of, sectors_of, street_of, wheel_distance, wheel_side


PATTERN_FACTORS = [
    "number",
    "colour",
    "odd_even",
    "low_high",
    "dozen",
    "column",
    "street",
    "sector",
    "arc",
    "wheel_side",
]


@dataclass(frozen=True)
class Pattern:
    factor: str
    pattern_type: str
    length: int
    values: tuple[str, ...]

    @property
    def key(self) -> tuple[str, str, int, tuple[str, ...]]:
        return (self.factor, self.pattern_type, self.length, self.values)


def primary_sector(number: int) -> str:
    sectors = sectors_of(number)
    return sectors[0] if sectors else "none"


def primary_arc(number: int, arcs: dict[str, list[int]] | None = None) -> str:
    arcs_found = arcs_of(number, arcs)
    return arcs_found[0] if arcs_found else "none"


def factor_sequence(outcomes: Sequence[int], factor: str, arcs: dict[str, list[int]] | None = None) -> list[str]:
    values: list[str] = []
    for number in outcomes:
        if factor == "number":
            values.append(str(number))
        elif factor == "colour":
            values.append(colour_of(number))
        elif factor == "odd_even":
            values.append(odd_even_of(number))
        elif factor == "low_high":
            values.append(low_high_of(number))
        elif factor == "dozen":
            values.append(dozen_of(number) or "zero")
        elif factor == "column":
            values.append(column_of(number) or "zero")
        elif factor == "street":
            values.append(street_of(number) or "zero")
        elif factor == "sector":
            values.append(primary_sector(number))
        elif factor == "arc":
            values.append(primary_arc(number, arcs))
        elif factor == "wheel_side":
            values.append(wheel_side(number))
        else:
            raise KeyError(f"Unknown pattern factor {factor!r}.")
    return values


def symbolic_pattern_types(values: Sequence[str]) -> list[str]:
    length = len(values)
    found: list[str] = []
    if length == 3 and values[0] == values[2] and values[0] != values[1]:
        found.append("ABA")
        found.append("repeat-break-return")
    if length == 4:
        a, b, c, d = values
        if a == c and b == d and a != b:
            found.append("ABAB")
        if a == b and c == d and a != c:
            found.append("AABB")
        if a == b == c and c != d:
            found.append("AAAB")
        if a != b and b == c == d:
            found.append("ABBB")
        if a == b == c == d:
            found.append("AAAA")
            found.append("BBBB")
        if a == b and a != c and a == d:
            found.append("AABA")
        if a == d and b == c and a != b:
            found.append("ABBA")
        if a == d and len({a, b, c}) == 3:
            found.append("ABCA")
    if length >= 3:
        unique_counts = [len(set(values[:i])) for i in range(1, len(values) + 1)]
        if len(set(values)) < len(values) or unique_counts[-1] < unique_counts[-2]:
            found.append("compression")
        counts = Counter(values)
        if len(counts) == len(values):
            found.append("expansion")
    if length >= 3 and len(set(values)) == 1:
        if values[0] in {"red", "black", "green"}:
            found.append("colour persistence")
        elif values[0].startswith("dozen"):
            found.append("dozen persistence")
        elif values[0].startswith("column"):
            found.append("column persistence")
        elif values[0] in {"voisins", "tiers", "orphelins", "zero_spiel"}:
            found.append("sector persistence")
        elif values[0].startswith("arc"):
            found.append("arc persistence")
    if length >= 4 and all(values[i] != values[i - 1] for i in range(1, len(values))):
        if set(values).issubset({"red", "black"}):
            found.append("colour alternation")
        if set(values).issubset({"odd", "even"}):
            found.append("odd/even alternation")
        if set(values).issubset({"low", "high"}):
            found.append("low/high alternation")
    if length >= 3 and all(value.startswith("dozen") for value in values):
        if values[0] == values[-1] and len(set(values)) > 1:
            found.append("dozen oscillation")
    if length >= 3 and all(value.startswith("column") for value in values):
        if len(set(values)) >= 3:
            found.append("column rotation")
    if length >= 3 and all(value.startswith("street") or value == "zero" for value in values):
        if values[-1] != values[-2] and values[-2] == values[-3]:
            found.append("street escape")
    if length >= 3 and all(value in {"voisins", "tiers", "orphelins", "zero_spiel"} for value in values):
        if len(set(values)) >= 3:
            found.append("sector rotation")
    if length >= 3 and all(value.startswith("arc") or value == "none" for value in values):
        if len(set(values)) >= 3:
            found.append("arc rotation")
    return found


def numeric_pattern_types(numbers: Sequence[int]) -> list[str]:
    found: list[str] = []
    if len(numbers) < 3:
        return found
    deltas = [numbers[i] - numbers[i - 1] for i in range(1, len(numbers))]
    if all(delta > 0 for delta in deltas):
        found.append("increasing numeric rhythm")
    if all(delta < 0 for delta in deltas):
        found.append("decreasing numeric rhythm")
    if len(set(deltas)) == 1:
        found.append("arithmetic delta pattern")
    wheel_deltas = [wheel_distance(numbers[i - 1], numbers[i]) for i in range(1, len(numbers))]
    if wheel_deltas and max(wheel_deltas) <= 5:
        found.append("wheel-neighbour drift")
    return found


def detect_patterns_for_window(outcomes: Sequence[int], arcs: dict[str, list[int]] | None = None) -> list[Pattern]:
    patterns: list[Pattern] = []
    for length in (3, 4, 5):
        if len(outcomes) < length:
            continue
        window = list(outcomes[-length:])
        for factor in PATTERN_FACTORS:
            values = tuple(factor_sequence(window, factor, arcs))
            for pattern_type in symbolic_pattern_types(values):
                patterns.append(Pattern(factor, pattern_type, length, values))
        number_values = tuple(str(number) for number in window)
        for pattern_type in numeric_pattern_types(window):
            patterns.append(Pattern("number", pattern_type, length, number_values))
    return patterns


def detect_all_window_patterns(outcomes: Sequence[int], arcs: dict[str, list[int]] | None = None) -> dict[int, list[Pattern]]:
    return {end: detect_patterns_for_window(outcomes[:end], arcs) for end in range(1, len(outcomes) + 1)}
