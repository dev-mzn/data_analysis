

RED_NUMBERS = {
    1, 3, 5, 7, 9,
    12, 14, 16, 18,
    19, 21, 23, 25, 27,
    30, 32, 34, 36
}

def get_color(number: int) -> str:
    if number == 0:
        return "G"
    return "R" if number in RED_NUMBERS else "B"

def get_parity(number: int) -> str:
    if number == 0:
        return "Z"
    return "E" if number % 2 == 0 else "O"


def identify_pattern(values: list[str]) -> str:
    """
    Converts values into a shape pattern.

    Examples:
        ["R", "B", "R", "B"] -> "ABAB"
        ["R", "R", "B", "B"] -> "AABB"
        ["E", "E", "E", "O"] -> "AAAB"
    """
    value_to_letter = {}
    next_letter = ord("A")
    pattern = []

    for value in values:
        if value not in value_to_letter:
            value_to_letter[value] = chr(next_letter)
            next_letter += 1

        pattern.append(value_to_letter[value])

    return "".join(pattern)


def recent_colors(recent_numbers: list[int], size: int = 4) -> list[str]:
    """
    Returns colors for the most recent numbers.
    """
    return [get_color(n) for n in recent_numbers[:size]]


def recent_parities(recent_numbers: list[int], size: int = 4) -> list[str]:
    """
    Returns parity for the most recent numbers.
    """
    return [get_parity(n) for n in recent_numbers[:size]]

def describe_pattern(values: list[str]) -> str:
    if len(values) < 4:
        return "NOT_ENOUGH_VALUES"

    recent_four = values[:4]
    pattern = identify_pattern(recent_four)

    pattern_names = {
        "AAAA": "ALL_SAME",
        "AAAB": "THREE_SAME_THEN_CHANGE",
        "ABBB": "CHANGE_THEN_THREE_SAME",
        "AABB": "TWO_THEN_TWO",
        "ABBA": "MIRROR",
        "ABAB": "ZIGZAG",
        "ABAC": "PARTIAL_REPEAT",
        "ABCD": "ALL_DIFFERENT",
    }

    return pattern_names.get(pattern, f"OTHER_{pattern}")


def get_size(number: int) -> str:
    """
    Returns:
        "S" -> Small (1-18)
        "B" -> Big (19-36)
        "Z" -> Zero
    """
    if number == 0:
        return "Z"

    return "S" if number <= 18 else "B"

def recent_sizes(recent_numbers: list[int], size: int = 4) -> list[str]:
    """
    Returns the Big/Small values for the most recent numbers.
    """
    return [get_size(n) for n in recent_numbers[:size]]


def filter_numbers(filters: list[str]) -> list[int]:
    """
    Filters examples:

    ["R"]            -> All red numbers
    ["E"]            -> All even numbers
    ["S"]            -> All small numbers
    ["R", "E"]       -> Red AND Even
    ["R", "E", "S"]  -> Red AND Even AND Small
    ["G"]            -> [0]
    """

    result = []

    for number in range(37):

        valid = True

        for f in filters:

            if f in ("R", "B", "G"):
                if get_color(number) != f:
                    valid = False
                    break

            elif f in ("E", "O", "Z"):
                if get_parity(number) != f:
                    valid = False
                    break

            elif f in ("S", "B"):
                if get_size(number) != f:
                    valid = False
                    break

        if valid:
            result.append(number)

    return result


VOISINS = {
    22, 18, 29, 7, 28, 12, 35, 3,
    26, 0, 32, 15, 19, 4, 21, 2, 25
}

TIERS = {
    27, 13, 36, 11, 30, 8,
    23, 10, 5, 24, 16, 33
}

ORPHELINS = {
    1, 20, 14, 31, 9, 17, 34, 6
}

ZERO_SPIEL = {
    12, 35, 3, 26, 0, 32, 15
}


def get_sectors(number: int) -> list[str]:
    """
    Returns all sector memberships.

    Example:
        0 -> ["V", "ZS"]
        22 -> ["V"]
        27 -> ["T"]
    """

    sectors = []

    if number in VOISINS:
        sectors.append("V")

    if number in TIERS:
        sectors.append("T")

    if number in ORPHELINS:
        sectors.append("O")

    if number in ZERO_SPIEL:
        sectors.append("ZS")

    return sectors


def get_repeated_recent_feature(
    feature_values: list[str],
    minimum_repeat: int = 2,
    maximum_check: int = 4,
) -> dict:
    """
    Finds how many times the latest feature has repeated continuously.

    Examples:
        ["R", "R", "R", "B"] -> value="R", repeat_count=3
        ["E", "E", "O", "E"] -> value="E", repeat_count=2
        ["S", "B", "S", "S"] -> no repeated feature

    Important:
        feature_values[0] must be the latest result.
    """
    if not feature_values:
        return {
            "is_repeated": False,
            "value": None,
            "repeat_count": 0,
        }

    values_to_check = feature_values[:maximum_check]
    latest_value = values_to_check[0]

    repeat_count = 0

    for value in values_to_check:
        if value == latest_value:
            repeat_count += 1
        else:
            break

    return {
        "is_repeated": repeat_count >= minimum_repeat,
        "value": latest_value if repeat_count >= minimum_repeat else None,
        "repeat_count": repeat_count,
    }


# def filter_numbers_by_features(
#     color: str | None = None,
#     parity: str | None = None,
#     size: str | None = None,
#     sector: str | None = None,
# ) -> list[int]:
#     """
#     Returns roulette numbers matching all supplied features.
#
#     Examples:
#         color="R"
#         parity="E"
#         size="S"
#         sector="V"
#
#     Any feature set to None is ignored.
#     """
#     selected_numbers = []
#
#     for number in range(37):
#
#         if color is not None and get_color(number) != color:
#             continue
#
#         if parity is not None and get_parity(number) != parity:
#             continue
#
#         if size is not None and get_size(number) != size:
#             continue
#
#         if sector is not None and get_sectors(number) != sector:
#             continue
#
#         selected_numbers.append(number)
#
#     return selected_numbers


def get_sector(number: int) -> str:
    """
    Returns:
        V -> Voisins
        T -> Tiers
        O -> Orphelins
    """

    if number in VOISINS:
        return "V"

    if number in TIERS:
        return "T"

    if number in ORPHELINS:
        return "O"

    raise ValueError(f"Unknown number: {number}")


def get_dozen(number: int) -> str:
    if number == 0:
        return "Z"

    if 1 <= number <= 12:
        return "D1"

    if 13 <= number <= 24:
        return "D2"

    if 25 <= number <= 36:
        return "D3"

    raise ValueError(f"Invalid roulette number: {number}")


def get_column(number: int) -> str:
    if number == 0:
        return "Z"

    remainder = number % 3

    if remainder == 1:
        return "C1"

    if remainder == 2:
        return "C2"

    return "C3"


def get_recent_repeat(values: list[str], max_spins: int = 4) -> dict:
    """
    Values must be latest-first.

    Examples:
        ["R", "R", "R", "B"] -> repeated for 3 spins
        ["E", "E", "O", "E"] -> repeated for 2 spins
        ["S", "B", "S", "B"] -> no repeat
    """

    if not values:
        return {
            "is_repeated": False,
            "value": None,
            "repeat_count": 0,
        }

    latest_value = values[0]
    repeat_count = 1

    for value in values[1:max_spins]:
        if value != latest_value:
            break

        repeat_count += 1

    return {
        "is_repeated": repeat_count >= 2,
        "value": latest_value,
        "repeat_count": repeat_count,
    }

def filter_numbers_by_features(
    numbers: list[int] | None = None,
    color: str | None = None,
    parity: str | None = None,
    size: str | None = None,
    dozen: str | None = None,
    column: str | None = None,
    sector: str | None = None,
) -> list[int]:
    """
    Returns numbers matching all provided feature filters.
    """

    candidates = list(range(37)) if numbers is None else list(numbers)

    if color is not None:
        candidates = [
            number
            for number in candidates
            if get_color(number) == color
        ]

    if parity is not None:
        candidates = [
            number
            for number in candidates
            if get_parity(number) == parity
        ]

    if size is not None:
        candidates = [
            number
            for number in candidates
            if get_size(number) == size
        ]

    if dozen is not None:
        candidates = [
            number
            for number in candidates
            if get_dozen(number) == dozen
        ]

    if column is not None:
        candidates = [
            number
            for number in candidates
            if get_column(number) == column
        ]

    if sector is not None:
        candidates = [
            number
            for number in candidates
            if get_sector(number) == sector
        ]

    return candidates