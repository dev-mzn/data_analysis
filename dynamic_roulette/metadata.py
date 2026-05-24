"""Canonical European roulette metadata and helper functions."""

from __future__ import annotations

from dataclasses import dataclass


SAFETY_NOTE = (
    "Roulette outcomes are independent by theory. This tool detects historical "
    "state behaviour and recent pattern pressure only. It does not guarantee "
    "future outcomes."
)

WHEEL_ORDER = [
    0,
    32,
    15,
    19,
    4,
    21,
    2,
    25,
    17,
    34,
    6,
    27,
    13,
    36,
    11,
    30,
    8,
    23,
    10,
    5,
    24,
    16,
    33,
    1,
    20,
    14,
    31,
    9,
    22,
    18,
    29,
    7,
    28,
    12,
    35,
    3,
    26,
]

WHEEL_INDEX = {number: index for index, number in enumerate(WHEEL_ORDER)}

COLUMNS = {
    "column_1": [1, 4, 7, 10, 13, 16, 19, 22, 25, 28, 31, 34],
    "column_2": [2, 5, 8, 11, 14, 17, 20, 23, 26, 29, 32, 35],
    "column_3": [3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 33, 36],
}

RED_NUMBERS = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
BLACK_NUMBERS = {2, 4, 6, 8, 10, 11, 13, 15, 17, 20, 22, 24, 26, 28, 29, 31, 33, 35}

SECTORS = {
    "voisins": [22, 18, 29, 7, 28, 12, 35, 3, 26, 0, 32, 15, 19, 4, 21, 2, 25],
    "tiers": [27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33],
    "orphelins": [1, 20, 14, 31, 9, 17, 34, 6],
    "zero_spiel": [12, 35, 3, 26, 0, 32, 15],
}

DEFAULT_ARC_DEFINITIONS = {
    "arc_a": (19, 11),
    "arc_b": (30, 24),
    "arc_c": (16, 28),
    "arc_d": (12, 15),
}


@dataclass(frozen=True)
class NumberMetadata:
    number: int
    column: str | None
    dozen: str | None
    street: str | None
    colour: str
    low_high: str
    odd_even: str
    sectors: tuple[str, ...]


def validate_number(number: int) -> None:
    if not isinstance(number, int) or number < 0 or number > 36:
        raise ValueError(f"Invalid roulette number {number!r}; expected integer 0 to 36.")


def column_of(number: int) -> str | None:
    validate_number(number)
    if number == 0:
        return None
    for name, values in COLUMNS.items():
        if number in values:
            return name
    raise ValueError(f"No column mapping found for {number}.")


def dozen_of(number: int) -> str | None:
    validate_number(number)
    if number == 0:
        return None
    return f"dozen_{((number - 1) // 12) + 1}"


def street_of(number: int) -> str | None:
    validate_number(number)
    if number == 0:
        return None
    start = ((number - 1) // 3) * 3 + 1
    return f"street_{start}_{start + 2}"


def colour_of(number: int) -> str:
    validate_number(number)
    if number == 0:
        return "green"
    if number in RED_NUMBERS:
        return "red"
    if number in BLACK_NUMBERS:
        return "black"
    raise ValueError(f"No colour mapping found for {number}.")


def low_high_of(number: int) -> str:
    validate_number(number)
    if number == 0:
        return "zero"
    return "low" if number <= 18 else "high"


def odd_even_of(number: int) -> str:
    validate_number(number)
    if number == 0:
        return "zero"
    return "even" if number % 2 == 0 else "odd"


def sectors_of(number: int) -> tuple[str, ...]:
    validate_number(number)
    return tuple(name for name, values in SECTORS.items() if number in values)


def arc_numbers(start: int, end: int) -> list[int]:
    validate_number(start)
    validate_number(end)
    start_index = WHEEL_INDEX[start]
    end_index = WHEEL_INDEX[end]
    values = [start]
    index = start_index
    while WHEEL_ORDER[index] != end:
        index = (index + 1) % len(WHEEL_ORDER)
        values.append(WHEEL_ORDER[index])
    return values


def build_arcs(definitions: dict[str, tuple[int, int]] | None = None) -> dict[str, list[int]]:
    definitions = definitions or DEFAULT_ARC_DEFINITIONS
    return {name: arc_numbers(start, end) for name, (start, end) in definitions.items()}


DEFAULT_ARCS = build_arcs()


def arcs_of(number: int, arcs: dict[str, list[int]] | None = None) -> tuple[str, ...]:
    validate_number(number)
    arcs = arcs or DEFAULT_ARCS
    return tuple(name for name, values in arcs.items() if number in values)


def wheel_neighbours(number: int, radius: int = 2) -> list[int]:
    validate_number(number)
    if radius < 0:
        raise ValueError("radius must be non-negative.")
    center = WHEEL_INDEX[number]
    return [WHEEL_ORDER[(center + offset) % len(WHEEL_ORDER)] for offset in range(-radius, radius + 1)]


def wheel_distance(a: int, b: int) -> int:
    validate_number(a)
    validate_number(b)
    distance = abs(WHEEL_INDEX[a] - WHEEL_INDEX[b])
    return min(distance, len(WHEEL_ORDER) - distance)


def clockwise_distance(a: int, b: int) -> int:
    validate_number(a)
    validate_number(b)
    return (WHEEL_INDEX[b] - WHEEL_INDEX[a]) % len(WHEEL_ORDER)


def wheel_side(number: int) -> str:
    validate_number(number)
    return "wheel_side_1" if WHEEL_INDEX[number] < 19 else "wheel_side_2"


def metadata_for(number: int) -> NumberMetadata:
    validate_number(number)
    return NumberMetadata(
        number=number,
        column=column_of(number),
        dozen=dozen_of(number),
        street=street_of(number),
        colour=colour_of(number),
        low_high=low_high_of(number),
        odd_even=odd_even_of(number),
        sectors=sectors_of(number),
    )


def value_for_factor(number: int, factor: str, arcs: dict[str, list[int]] | None = None) -> str | tuple[str, ...] | None:
    if factor == "number":
        return str(number)
    if factor == "colour":
        return colour_of(number)
    if factor == "odd_even":
        return odd_even_of(number)
    if factor == "low_high":
        return low_high_of(number)
    if factor == "dozen":
        return dozen_of(number)
    if factor == "column":
        return column_of(number)
    if factor == "street":
        return street_of(number)
    if factor == "sector":
        return sectors_of(number)
    if factor == "arc":
        return arcs_of(number, arcs)
    if factor == "wheel_side":
        return wheel_side(number)
    raise KeyError(f"Unknown factor {factor!r}.")


def expected_probability(factor: str, value: str, arcs: dict[str, list[int]] | None = None) -> float:
    arcs = arcs or DEFAULT_ARCS
    if factor == "number":
        return 1 / 37
    if factor == "colour":
        return {"red": 18 / 37, "black": 18 / 37, "green": 1 / 37}[value]
    if factor in {"odd_even", "low_high"}:
        return {"odd": 18 / 37, "even": 18 / 37, "low": 18 / 37, "high": 18 / 37, "zero": 1 / 37}[value]
    if factor in {"dozen", "column"}:
        return 12 / 37
    if factor == "street":
        return 3 / 37
    if factor == "sector":
        return len(SECTORS[value]) / 37
    if factor == "arc":
        return len(arcs[value]) / 37
    if factor == "wheel_side":
        return (19 / 37) if value == "wheel_side_1" else (18 / 37)
    raise KeyError(f"Unknown expected probability for {factor!r}.")
