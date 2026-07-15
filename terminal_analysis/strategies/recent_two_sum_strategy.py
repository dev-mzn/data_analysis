# strategies/recent_two_sum_strategy.py
import string

from terminal_analysis.strategy_utils import get_numbers_for_terminal


def max_div_min(number: int | str):
    number = str(abs(int(number)))

    # Single digit
    if len(number) == 1:
        return [int(number)]

    left = int(number[0])
    right = int(number[1])

    # Handle zeros
    if left == 0:
        return [int(right)]

    if right == 0:
        return [int(left)]

    big = max(left, right)
    small = min(left, right)

    result = big / small

    # If division is not an integer, return both digits
    if not result.is_integer():
        return [int(small), int(big)]

    return [int(result)]

def select_recent_two_sum(recent_outcomes: list[int],feature_stats: dict | None = None,) -> dict:
    if len(recent_outcomes) < 2:
        return {"selected_numbers": [],"strategy_name": "RECENT_TWO_SUM","should_select": False,"skip_reason": "Need at least 2 recent outcomes.",}

    # 36 + 27  = 63 % 37 =26

    latest = recent_outcomes[0]
    previous = recent_outcomes[1]

    raw_sum = latest + previous

    result = max_div_min(raw_sum)
    selected_numbers = []
    if len(result)> 1:
        selected_number = get_numbers_for_terminal(result[0])
        selected_number.extend(get_numbers_for_terminal(result[1]))
    else:
        selected_number = get_numbers_for_terminal(result[0])


    selected_number.append( raw_sum % 37)

    return {
        "selected_numbers": [selected_number],
        "strategy_name": "RECENT_TWO_SUM",
        "should_select": True,
        "feature_key": f"{latest}+{previous}={raw_sum}",
        "confidence": 1.0,
        "quality_score": 1.0,
        "reason": f"{latest} + {previous} = {raw_sum}; selected {selected_number}",
    }