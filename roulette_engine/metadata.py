"""Canonical European roulette metadata and lookup helpers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

SAFETY_NOTE = (
    "Roulette outcomes are independent by theory. This tool detects historical "
    "state behaviour and recent pattern pressure only. It does not guarantee future outcomes."
)

WHEEL_ORDER = [
    0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10,
    5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26,
]

COLUMNS = {
    1: [1, 4, 7, 10, 13, 16, 19, 22, 25, 28, 31, 34],
    2: [2, 5, 8, 11, 14, 17, 20, 23, 26, 29, 32, 35],
    3: [3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 33, 36],
}

RED_NUMBERS = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
BLACK_NUMBERS = {2, 4, 6, 8, 10, 11, 13, 15, 17, 20, 22, 24, 26, 28, 29, 31, 33, 35}

SECTORS = {
    "Voisins": [22, 18, 29, 7, 28, 12, 35, 3, 26, 0, 32, 15, 19, 4, 21, 2, 25],
    "Tiers": [27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33],
    "Orphelins": [1, 20, 14, 31, 9, 17, 34, 6],
    "Zero Spiel": [12, 35, 3, 26, 0, 32, 15],
}

DEFAULT_ARCS = {
    "Arc A": (19, 11),
    "Arc B": (30, 24),
    "Arc C": (16, 28),
    "Arc D": (12, 15),
}


@dataclass(frozen=True)
class NumberMeta:
    number: int
    column: int | None
    dozen: int | None
    street: int | None
    colour: str
    low_high: str
    odd_even: str
    sectors: tuple[str, ...]
    wheel_side: str


def validate_number(number: int) -> int:
    if not isinstance(number, int) or number < 0 or number > 36:
        raise ValueError(f"Invalid roulette number {number!r}; expected an integer from 0 to 36.")
    return number


def column_of(number: int) -> int | None:
    validate_number(number)
    for column, values in COLUMNS.items():
        if number in values:
            return column
    return None


def dozen_of(number: int) -> int | None:
    validate_number(number)
    if number == 0:
        return None
    return ((number - 1) // 12) + 1


def street_of(number: int) -> int | None:
    validate_number(number)
    if number == 0:
        return None
    return ((number - 1) // 3) + 1


def colour_of(number: int) -> str:
    validate_number(number)
    if number == 0:
        return "green"
    if number in RED_NUMBERS:
        return "red"
    if number in BLACK_NUMBERS:
        return "black"
    raise ValueError(f"Number {number} is missing from colour metadata.")


def low_high_of(number: int) -> str:
    validate_number(number)
    if number == 0:
        return "zero"
    return "low" if number <= 18 else "high"


def odd_even_of(number: int) -> str:
    validate_number(number)
    if number == 0:
        return "zero"
    return "odd" if number % 2 else "even"


def sectors_of(number: int) -> tuple[str, ...]:
    validate_number(number)
    return tuple(name for name, values in SECTORS.items() if number in values)


def wheel_position(number: int) -> int:
    validate_number(number)
    return WHEEL_ORDER.index(number)


def wheel_side_of(number: int) -> str:
    pos = wheel_position(number)
    return "left" if pos < 19 else "right"


def wheel_neighbours(number: int, radius: int = 2) -> list[int]:
    validate_number(number)
    if radius < 0:
        raise ValueError("radius must be non-negative")
    idx = wheel_position(number)
    size = len(WHEEL_ORDER)
    return [WHEEL_ORDER[(idx + offset) % size] for offset in range(-radius, radius + 1)]


def clockwise_arc(start: int, end: int) -> list[int]:
    validate_number(start)
    validate_number(end)
    start_idx = wheel_position(start)
    end_idx = wheel_position(end)
    arc = []
    idx = start_idx
    while True:
        arc.append(WHEEL_ORDER[idx])
        if idx == end_idx:
            break
        idx = (idx + 1) % len(WHEEL_ORDER)
    return arc


def build_arcs(arc_defs: dict[str, tuple[int, int]] | None = None) -> dict[str, list[int]]:
    definitions = arc_defs or DEFAULT_ARCS
    return {name: clockwise_arc(start, end) for name, (start, end) in definitions.items()}


def arcs_of(number: int, arcs: dict[str, list[int]] | None = None) -> tuple[str, ...]:
    validate_number(number)
    active_arcs = arcs or build_arcs()
    return tuple(name for name, values in active_arcs.items() if number in values)


def wheel_distance(a: int, b: int) -> int:
    validate_number(a)
    validate_number(b)
    size = len(WHEEL_ORDER)
    raw = abs(wheel_position(a) - wheel_position(b))
    return min(raw, size - raw)


def signed_wheel_distance(a: int, b: int) -> int:
    validate_number(a)
    validate_number(b)
    size = len(WHEEL_ORDER)
    delta = (wheel_position(b) - wheel_position(a)) % size
    if delta > size // 2:
        delta -= size
    return delta


def metadata_for(number: int) -> NumberMeta:
    validate_number(number)
    return NumberMeta(
        number=number,
        column=column_of(number),
        dozen=dozen_of(number),
        street=street_of(number),
        colour=colour_of(number),
        low_high=low_high_of(number),
        odd_even=odd_even_of(number),
        sectors=sectors_of(number),
        wheel_side=wheel_side_of(number),
    )


def all_numbers() -> Iterable[int]:
    return range(37)
