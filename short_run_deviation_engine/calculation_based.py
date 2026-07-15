from common_utils import recent_parities, recent_colors, recent_sizes, get_repeated_recent_feature, \
    filter_numbers_by_features, get_sector, get_color, get_parity, get_size, get_dozen, get_column, get_recent_repeat

TRIGGER_TO_PICKS = {
    0: [9, 11, 14, 22, 31, 36],
    1: [5, 7, 17, 18, 21, 26],
    2: [4, 8, 10, 12, 15, 17],
    3: [4, 6, 9, 20, 22, 28],
    4: [3, 21, 23, 27, 28, 32],
    5: [11, 13, 17, 18, 33, 36],
    6: [1, 9, 14, 18, 24, 36],
    7: [16, 20, 23, 27, 30, 32],
    8: [7, 18, 28, 31, 33, 34],
    9: [6, 10, 15, 19, 29, 34],
    10: [1, 2, 15, 16, 22, 26],
    11: [5, 10, 19, 29, 32, 34],
    12: [1, 9, 16, 17, 27, 35],
    13: [0, 4, 14, 18, 28, 32],
    14: [3, 9, 23, 28, 31, 32],
    15: [2, 5, 21, 25, 26, 28],
    16: [6, 11, 17, 23, 28, 32],
    17: [7, 15, 22, 31, 33, 36],
    18: [0, 3, 6, 9, 14, 17],
    19: [0, 6, 15, 18, 22, 30],
    20: [4, 6, 22, 27, 28, 32],
    21: [1, 5, 9, 18, 20, 22],
    22: [9, 18, 28, 33, 34, 35],
    23: [5, 8, 13, 26, 31, 35],
    24: [14, 15, 20, 28, 32, 35],
    25: [3, 6, 12, 26, 28, 31],
    26: [4, 12, 15, 17, 22, 27],
    27: [8, 14, 17, 19, 28, 31],
    28: [5, 6, 14, 19, 26, 29],
    29: [9, 17, 18, 19, 21, 28],
    30: [6, 14, 25, 26, 27, 36],
    31: [6, 10, 11, 18, 24, 36],
    32: [10, 13, 17, 19, 22, 29],
    33: [1, 10, 20, 26, 28, 32],
    34: [3, 8, 20, 26, 29, 32],
    35: [6, 9, 12, 14, 23, 25],
    36: [7, 8, 12, 24, 26, 28],
}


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


def get_terminal_numbers(terminal: int) -> list[int]:
    """
    Returns all roulette numbers with the given terminal.

    Examples:
        2 -> [2, 12, 22, 32]
        7 -> [7, 17, 27]
        0 -> [0, 10, 20, 30]
        9 -> [9, 19, 29]
    """
    if not 0 <= terminal <= 9:
        raise ValueError("Terminal must be between 0 and 9.")

    if terminal == 0:
        return [0, 10, 20, 30]

    return list(range(terminal, 37, 10))


def cal_based_numbers(recent_outcomes: list[int], idx):
    if len(recent_outcomes) < 2:
        return {"selected_numbers": [], "strategy_name": "RECENT_TWO_SUM", "should_select": False,
                "skip_reason": "Need at least 2 recent outcomes.", }

    # 36 + 27  = 63 % 37 =26

    latest = recent_outcomes[0]
    previous = recent_outcomes[1]
    selected_numbers = []
    # raw_sum = latest + previous
    #
    # result = max_div_min(raw_sum)

    # if len(result)> 1:
    #     selected_number = get_numbers_for_terminal(result[0])
    #     selected_number.extend(get_numbers_for_terminal(result[1]))
    # else:
    #     selected_number = get_numbers_for_terminal(result[0])

    # selected_number.append( raw_sum % 37)

    if latest == 21:
        print(f"It was 21 ====> and terminal idx is  {idx} ")
        selected_numbers.extend(get_terminal_numbers(idx))
        # selected_numbers.append(latest)
        # selected_numbers.append(previous)
    else:
        print(f"<===  FINISHED LASTEST CALCULATION {latest} ====> ")

    return selected_numbers


def cal_based_numbers_1(recent_outcomes: list[int], idx):
    if len(recent_outcomes) < 2:
        return {"selected_numbers": [], "strategy_name": "RECENT_TWO_SUM", "should_select": False,
                "skip_reason": "Need at least 2 recent outcomes.", }
    latest = recent_outcomes[0]
    previous = recent_outcomes[1]
    selected_numbers = []
    if latest not in TRIGGER_TO_PICKS:
        raise ValueError(f"Invalid trigger: {latest}. Expected 0-36.")
    #
    # if latest == 13:
    #     print(f"It was 21 ====> and terminal idx is  {5} ")
    #     # selected_numbers.extend(get_terminal_numbers(5))
    #     selected_numbers.extend([17,25,2,21,4,19,15,32])
    # else:
    #     print(f"<===  FINISHED LASTEST CALCULATION {latest} ====> ")

    return TRIGGER_TO_PICKS[latest].copy()


def cal_based_numbers_2(recent_outcomes: list[int],idx: int,) -> list:
    if len(recent_outcomes) < 4:
        return []

    recent_four = recent_outcomes[:4]

    feature_values = {
        "color": [get_color(number) for number in recent_four],
        "parity": [get_parity(number) for number in recent_four],
        "size": [get_size(number) for number in recent_four],
        "dozen": [get_dozen(number) for number in recent_four],
        "column": [get_column(number) for number in recent_four],
        "sector": [get_sector(number) for number in recent_four],
    }

    repeated_features = {
        feature_name: get_recent_repeat(values)
        for feature_name, values in feature_values.items()
    }

    selected_numbers = list(range(37))
    applied_filters = []
    skipped_filters = []

    # Apply filters in the exact priority requested.
    feature_priority = [
        "color",
        "parity",
        "size",
        "dozen",
        "column",
        "sector",
    ]

    for feature_name in feature_priority:
        repeat_info = repeated_features[feature_name]

        if not repeat_info["is_repeated"]:
            continue

        feature_value = repeat_info["value"]

        filter_arguments = {
            "color": None,
            "parity": None,
            "size": None,
            "dozen": None,
            "column": None,
            "sector": None,
        }

        filter_arguments[feature_name] = feature_value

        filtered_numbers = filter_numbers_by_features(
            numbers=selected_numbers,
            **filter_arguments,
        )

        # Do not apply a filter if it removes every candidate.
        if not filtered_numbers:
            skipped_filters.append({
                "feature": feature_name,
                "value": feature_value,
                "repeat_count": repeat_info["repeat_count"],
                "reason": "Filter would remove all remaining numbers.",
            })
            continue

        selected_numbers = filtered_numbers

        applied_filters.append({
            "feature": feature_name,
            "value": feature_value,
            "repeat_count": repeat_info["repeat_count"],
            "remaining_numbers": selected_numbers.copy(),
        })

    if not applied_filters:
        return {
            "selected_numbers": [],
            "strategy_name": "CAL_BASED_NUMBERS_2",
            "should_select": False,
            "skip_reason": "No feature repeated consecutively in the latest 2-4 spins.",
            "recent_outcomes": recent_four,
            "feature_values": feature_values,
            "repeated_features": repeated_features,
        }

    data=  {
        "selected_numbers": selected_numbers,
        "strategy_name": "CAL_BASED_NUMBERS_2",
        "should_select": bool(selected_numbers),
        "skip_reason": None,
        "index": idx,
        "recent_outcomes": recent_four,
        "feature_values": feature_values,
        "repeated_features": repeated_features,
        "applied_filters": applied_filters,
        "skipped_filters": skipped_filters,
    }

    return selected_numbers
