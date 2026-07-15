from collections import Counter
from typing import List, Dict, Any


def get_column(n: int) -> str:
    if n == 0:
        return "ZERO"
    if n % 3 == 1:
        return "C1"
    if n % 3 == 2:
        return "C2"
    return "C3"


def get_dozen(n: int) -> str:
    if n == 0:
        return "ZERO"
    if 1 <= n <= 12:
        return "D1"
    if 13 <= n <= 24:
        return "D2"
    return "D3"


def get_street(n: int) -> str:
    if n == 0:
        return "ZERO"
    return f"S{((n - 1) // 3) + 1}"


def direction(prev: int, curr: int) -> str:
    if curr > prev:
        return "UP"
    if curr < prev:
        return "DOWN"
    return "SAME"


def is_zigzag(directions: List[str], min_score: float = 0.65) -> tuple[bool, float]:
    usable = [d for d in directions if d in ("UP", "DOWN")]
    if len(usable) < 3:
        return False, 0.0

    alternations = 0
    total = 0

    for i in range(1, len(usable)):
        total += 1
        if usable[i] != usable[i - 1]:
            alternations += 1

    score = alternations / total if total else 0.0
    return score >= min_score, round(score, 2)


def detect_dynamic_series(
    recent_outcomes: List[int],
    window: int = 12,
) -> Dict[str, Any]:
    """
    Input must be latest -> oldest.
    Example:
    [21, 6, 15, 22, 33, 30, ...]

    Returns current series state.
    """

    if len(recent_outcomes) < 4:
        return {
            "series": "INSUFFICIENT_DATA",
            "reason": "Need at least 4 outcomes.",
        }

    latest_to_oldest = recent_outcomes[:window]
    chronological = list(reversed(latest_to_oldest))  # oldest -> latest

    number_directions = []
    column_moves = []
    dozen_moves = []
    street_moves = []
    jumps = []

    for i in range(1, len(chronological)):
        prev = chronological[i - 1]
        curr = chronological[i]

        number_directions.append(direction(prev, curr))
        column_moves.append((get_column(prev), get_column(curr)))
        dozen_moves.append((get_dozen(prev), get_dozen(curr)))
        street_moves.append((get_street(prev), get_street(curr)))
        jumps.append(abs(curr - prev))

    number_zigzag, number_zigzag_score = is_zigzag(number_directions)

    column_sequence = [get_column(n) for n in chronological]
    dozen_sequence = [get_dozen(n) for n in chronological]
    street_sequence = [get_street(n) for n in chronological]

    column_changes = sum(
        1 for i in range(1, len(column_sequence))
        if column_sequence[i] != column_sequence[i - 1]
    )

    dozen_changes = sum(
        1 for i in range(1, len(dozen_sequence))
        if dozen_sequence[i] != dozen_sequence[i - 1]
    )

    street_changes = sum(
        1 for i in range(1, len(street_sequence))
        if street_sequence[i] != street_sequence[i - 1]
    )

    up_count = number_directions.count("UP")
    down_count = number_directions.count("DOWN")
    same_count = number_directions.count("SAME")

    avg_jump = round(sum(jumps) / len(jumps), 2)
    recent_numbers = chronological[-5:]

    if number_zigzag:
        series = "NUMBER_ZIGZAG"
    elif up_count >= len(number_directions) * 0.65:
        series = "UP_TREND"
    elif down_count >= len(number_directions) * 0.65:
        series = "DOWN_TREND"
    elif column_changes >= len(column_sequence) * 0.65:
        series = "COLUMN_ROTATION"
    elif dozen_changes >= len(dozen_sequence) * 0.65:
        series = "DOZEN_ROTATION"
    elif street_changes >= len(street_sequence) * 0.65:
        series = "STREET_MOVEMENT"
    else:
        series = "MIXED_RANDOM_PRESSURE"

    return {
        "latest_number": recent_outcomes[0],
        "window_used": len(latest_to_oldest),
        "series": series,
        "number_zigzag": number_zigzag,
        "number_zigzag_score": number_zigzag_score,
        "number_directions": number_directions,
        "up_count": up_count,
        "down_count": down_count,
        "same_count": same_count,
        "avg_jump": avg_jump,
        "recent_numbers_chronological": recent_numbers,
        "column_sequence": column_sequence,
        "dozen_sequence": dozen_sequence,
        "street_sequence": street_sequence,
        "reason": (
            f"Detected {series}. "
            f"Zigzag score={number_zigzag_score}, "
            f"UP={up_count}, DOWN={down_count}, AVG_JUMP={avg_jump}."
        ),
    }


# Example usage
numbers = [
27,33,0,16,4,12,22,26,32,27,11,6,7,23,7,9,29,22,14,9,21,18,36,5,25,16,36,27,5,14,1,14,7,12,30,35,22,12,4,21,6,15,22,33,30,25,24,1,15,0,26,31,9,21,8,28,10,16,7,15,35,0,26,24,7,25,33,28,21,36,27
]

result = detect_dynamic_series(numbers, window=12)
print(result)