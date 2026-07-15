import math
from collections import Counter, defaultdict


def get_terminal(n: int) -> int:
    return n % 10


def expected_next_decreasing_terminal(last_two_outcomes):
    if len(last_two_outcomes) < 2:
        return None

    t1 = get_terminal(last_two_outcomes[-2])
    t2 = get_terminal(last_two_outcomes[-1])

    high = max(t1, t2)
    low = min(t1, t2)

    value_to_return = high - low
    if value_to_return > 0:
        return value_to_return

    return None


def get_numbers_for_terminal(terminal: int) -> list[int]:
    if terminal is None:
        return []

    if not (0 <= terminal <= 9):
        raise ValueError("Terminal must be between 0 and 9.")

    return [n for n in range(37) if n % 10 == terminal]


def percentile(values: list[int], pct_value: float):
    if not values:
        return None

    values = sorted(values)
    index = math.ceil((pct_value / 100) * len(values)) - 1
    index = max(0, min(index, len(values) - 1))

    return values[index]


def pct(value: int, total: int) -> float:
    return (value / total * 100) if total else 0.0


def baseline_hit_rate(numbers_count: int) -> float:
    return (numbers_count / 37) * 100


def baseline_win_within_losses(numbers_count: int, losses_allowed: int) -> float:
    attempts = losses_allowed + 1
    miss_probability = (37 - numbers_count) / 37
    return (1 - (miss_probability ** attempts)) * 100


# ============================================================
# NEW TERMINAL TRIGGER ENGINE
# ============================================================

def circular_terminal_gap(from_terminal: int, to_terminal: int) -> int:
    """
    Returns signed shortest terminal movement between -5 and +5.
    Example:
        8 -> 9 = +1
        9 -> 0 = +1
        0 -> 9 = -1
    """
    raw = (to_terminal - from_terminal) % 10
    if raw > 5:
        raw -= 10
    return raw


def apply_terminal_gap(terminal: int, gap: int) -> int:
    return (terminal + gap) % 10


def _add_vote(votes: Counter, details: list, terminal: int, weight: float, trigger: str, reason: str):
    if terminal is None:
        return
    terminal = terminal % 10
    votes[terminal] += weight
    details.append({
        "trigger": trigger,
        "terminal": terminal,
        "numbers": get_numbers_for_terminal(terminal),
        "weight": round(weight, 3),
        "reason": reason,
    })


def suggest_terminal_triggers(recent_outcomes: list[int],max_terminals: int = 2,min_confidence: float = 0.30,) -> dict:
    """
    Dynamic terminal trigger engine.

    Input:
        recent_outcomes must be chronological:
        oldest -> latest

    Output:
        {
            "selected_terminals": [4, 6],
            "selected_numbers": [4,14,24,34,6,16,26,36],
            "confidence": 0.78,
            "votes": {...},
            "details": [...]
        }

    You can call it like:

        result = suggest_terminal_triggers(spins[-10:])
        numbers_to_select = result["selected_numbers"]
    """
    print("RECENT OUTCOMES:{}".format(recent_outcomes))
    if len(recent_outcomes) < 2:
        return {
            "selected_terminals": [],
            "selected_numbers": [],
            "confidence": 0.0,
            "votes": {},
            "details": [],
            "reason": "Need at least 2 outcomes.",
        }

    numbers = recent_outcomes
    terminals = [get_terminal(n) for n in numbers]

    votes = Counter()
    details = []

    last_number = numbers[-1]
    prev_number = numbers[-2]

    last_terminal = terminals[-1]
    prev_terminal = terminals[-2]

    number_gap = last_number - prev_number
    terminal_gap = circular_terminal_gap(prev_terminal, last_terminal)

    # --------------------------------------------------------
    # 1. Consecutive +/-1 number trigger
    # --------------------------------------------------------
    if abs(number_gap) == 1:
        predicted = apply_terminal_gap(last_terminal, 1 if number_gap > 0 else -1)
        _add_vote(
            votes,
            details,
            predicted,
            1.00,
            "CONSECUTIVE_NUMBER_GAP_1",
            f"Number moved by {number_gap}; continue terminal direction from {last_terminal} to {predicted}.",
        )

    # --------------------------------------------------------
    # 2. +/-2 number gap trigger
    # --------------------------------------------------------
    if abs(number_gap) == 2:
        predicted = apply_terminal_gap(last_terminal, 2 if number_gap > 0 else -2)
        _add_vote(
            votes,
            details,
            predicted,
            0.90,
            "SMALL_NUMBER_GAP_2",
            f"Number moved by {number_gap}; project same +2/-2 terminal movement.",
        )

    # --------------------------------------------------------
    # 3. Continue last terminal gap
    # --------------------------------------------------------
    if terminal_gap != 0:
        predicted = apply_terminal_gap(last_terminal, terminal_gap)
        _add_vote(
            votes,
            details,
            predicted,
            0.75,
            "CONTINUE_LAST_TERMINAL_GAP",
            f"Last terminal gap was {terminal_gap}; continue to terminal {predicted}.",
        )

    # --------------------------------------------------------
    # 4. Reverse last terminal gap
    # Useful because logs showed reverse-gap was also strong in backfill.
    # --------------------------------------------------------
    if terminal_gap != 0:
        predicted = apply_terminal_gap(last_terminal, -terminal_gap)
        _add_vote(
            votes,
            details,
            predicted,
            0.65,
            "REVERSE_LAST_TERMINAL_GAP",
            f"Last terminal gap was {terminal_gap}; reverse to terminal {predicted}.",
        )

    # --------------------------------------------------------
    # 5. Same terminal repeat trigger
    # --------------------------------------------------------
    repeat_count = 1
    for t in reversed(terminals[:-1]):
        if t == last_terminal:
            repeat_count += 1
        else:
            break

    if repeat_count >= 2:
        # After repeats, select neighbour terminals rather than same only.
        left = apply_terminal_gap(last_terminal, -1)
        right = apply_terminal_gap(last_terminal, 1)

        _add_vote(
            votes,
            details,
            left,
            0.70 + (repeat_count * 0.05),
            "TERMINAL_REPEAT_BREAK_LEFT",
            f"Terminal {last_terminal} repeated {repeat_count} times; expect break to neighbour {left}.",
        )
        _add_vote(
            votes,
            details,
            right,
            0.70 + (repeat_count * 0.05),
            "TERMINAL_REPEAT_BREAK_RIGHT",
            f"Terminal {last_terminal} repeated {repeat_count} times; expect break to neighbour {right}.",
        )

    # --------------------------------------------------------
    # 6. Direction momentum trigger
    # --------------------------------------------------------
    recent_gaps = [
        circular_terminal_gap(terminals[i - 1], terminals[i])
        for i in range(1, len(terminals))
    ]

    last_5_gaps = recent_gaps[-5:]
    ups = sum(1 for g in last_5_gaps if g > 0)
    downs = sum(1 for g in last_5_gaps if g < 0)

    if len(last_5_gaps) >= 3:
        if ups >= 4:
            predicted = apply_terminal_gap(last_terminal, 1)
            _add_vote(
                votes,
                details,
                predicted,
                0.85,
                "TERMINAL_UP_MOMENTUM",
                f"{ups}/{len(last_5_gaps)} recent terminal gaps were upward.",
            )

        if downs >= 4:
            predicted = apply_terminal_gap(last_terminal, -1)
            _add_vote(
                votes,
                details,
                predicted,
                0.85,
                "TERMINAL_DOWN_MOMENTUM",
                f"{downs}/{len(last_5_gaps)} recent terminal gaps were downward.",
            )

    # --------------------------------------------------------
    # 7. Exhaustion trigger
    # --------------------------------------------------------
    if len(last_5_gaps) >= 5:
        if ups >= 5:
            predicted = apply_terminal_gap(last_terminal, -1)
            _add_vote(
                votes,
                details,
                predicted,
                0.95,
                "UP_EXHAUSTION_REVERSAL",
                "Terminal moved upward 5 times recently; expect reversal.",
            )

        if downs >= 5:
            predicted = apply_terminal_gap(last_terminal, 1)
            _add_vote(
                votes,
                details,
                predicted,
                0.95,
                "DOWN_EXHAUSTION_REVERSAL",
                "Terminal moved downward 5 times recently; expect reversal.",
            )

    # --------------------------------------------------------
    # 8. Constant gap trigger
    # --------------------------------------------------------
    if len(recent_gaps) >= 3:
        g1, g2, g3 = recent_gaps[-3:]
        if g1 == g2 == g3 and g1 != 0:
            predicted = apply_terminal_gap(last_terminal, g1)
            _add_vote(
                votes,
                details,
                predicted,
                1.10,
                "CONSTANT_TERMINAL_GAP",
                f"Last 3 terminal gaps were constant: {g1}.",
            )

    # --------------------------------------------------------
    # 9. Gap acceleration trigger
    # --------------------------------------------------------
    if len(recent_gaps) >= 3:
        g1, g2, g3 = recent_gaps[-3:]
        if g1 > 0 and g2 > 0 and g3 > 0 and g1 < g2 < g3:
            predicted = apply_terminal_gap(last_terminal, min(g3 + 1, 5))
            _add_vote(
                votes,
                details,
                predicted,
                0.80,
                "GAP_ACCELERATION_UP",
                f"Terminal gaps accelerating upward: {g1}, {g2}, {g3}.",
            )

        if g1 < 0 and g2 < 0 and g3 < 0 and g1 > g2 > g3:
            predicted = apply_terminal_gap(last_terminal, max(g3 - 1, -5))
            _add_vote(
                votes,
                details,
                predicted,
                0.80,
                "GAP_ACCELERATION_DOWN",
                f"Terminal gaps accelerating downward: {g1}, {g2}, {g3}.",
            )

    # --------------------------------------------------------
    # 10. Oscillation ABAB trigger
    # --------------------------------------------------------
    if len(terminals) >= 4:
        a, b, c, d = terminals[-4:]
        if a == c and b == d and a != b:
            predicted = a
            _add_vote(
                votes,
                details,
                predicted,
                1.00,
                "TERMINAL_OSCILLATION_ABAB",
                f"Detected ABAB terminal pattern {a},{b},{c},{d}; expect {predicted}.",
            )

    # --------------------------------------------------------
    # 11. Hot terminal recent window
    # --------------------------------------------------------
    hot_window = terminals[-20:]
    counts = Counter(hot_window)
    hot_terminal, hot_count = counts.most_common(1)[0]

    if hot_count >= 3:
        _add_vote(
            votes,
            details,
            hot_terminal,
            0.50 + (hot_count / max(1, len(hot_window))),
            "HOT_TERMINAL_RECENT_WINDOW",
            f"Terminal {hot_terminal} appeared {hot_count}/{len(hot_window)} times recently.",
        )

    # --------------------------------------------------------
    # 12. Cold terminal recovery
    # --------------------------------------------------------
    if len(terminals) >= 15:
        recent_15 = set(terminals[-15:])
        cold_terminals = [t for t in range(10) if t not in recent_15]

        for t in cold_terminals[:2]:
            _add_vote(
                votes,
                details,
                t,
                0.35,
                "COLD_TERMINAL_RECOVERY",
                f"Terminal {t} missing in last 15 outcomes.",
            )

    # --------------------------------------------------------
    # Final selection
    # --------------------------------------------------------
    if not votes:
        return {
            "selected_terminals": [],
            "selected_numbers": [],
            "confidence": 0.0,
            "votes": {},
            "details": [],
            "reason": "No terminal trigger fired.",
        }

    total_score = sum(votes.values())
    ranked = votes.most_common()

    selected_terminals = [
        terminal
        for terminal, score in ranked[:max_terminals]
        if (score / total_score) >= min_confidence or len(ranked) == 1
    ]

    selected_numbers = []
    for terminal in selected_terminals:
        selected_numbers.extend(get_numbers_for_terminal(terminal))

    confidence = sum(votes[t] for t in selected_terminals) / total_score

    return {
        "selected_terminals": selected_terminals,
        "selected_numbers": sorted(selected_numbers),
        "confidence": round(confidence, 4),
        "votes": {terminal: round(score, 3) for terminal, score in ranked},
        "details": details,
        "reason": "Dynamic terminal trigger vote completed.",
    }

def suggest_terminal_triggers_v2(
    recent_outcomes: list[int],
    max_terminals: int = 2,
    min_confidence: float = 0.30,
) -> dict:
    """
    Adaptive recent-only terminal trigger engine.

    Same signature as suggest_terminal_triggers().

    Uses maximum latest 13 numbers only.
    Does NOT require historical CSV.

    It does two things:
    1. Detects current trigger signals.
    2. Looks backward inside the same recent 13 numbers to see which trigger
       type was working recently, then adjusts trigger weights dynamically.
    """

    recent_outcomes = list(recent_outcomes)[-13:]

    if len(recent_outcomes) < 3:
        return {
            "selected_terminals": [],
            "selected_numbers": [],
            "confidence": 0.0,
            "votes": {},
            "details": [],
            "reason": "Need at least 3 recent outcomes for v2 adaptive trigger.",
        }

    numbers = recent_outcomes
    terminals = [get_terminal(n) for n in numbers]

    votes = Counter()
    details = []

    def add_vote(terminal: int, weight: float, trigger: str, reason: str):
        _add_vote(votes, details, terminal, weight, trigger, reason)

    def trigger_candidates(history_numbers: list[int]) -> dict[str, list[int]]:
        """
        Generate trigger predictions using only history available at that point.
        Returns trigger_name -> predicted terminals.
        """
        if len(history_numbers) < 2:
            return {}

        h_terms = [get_terminal(n) for n in history_numbers]
        out = defaultdict(list)

        last_num = history_numbers[-1]
        prev_num = history_numbers[-2]
        last_t = h_terms[-1]
        prev_t = h_terms[-2]

        num_gap = last_num - prev_num
        terminal_gap = circular_terminal_gap(prev_t, last_t)

        # 1. Consecutive +/-1 number gap
        if abs(num_gap) == 1:
            out["CONSECUTIVE_NUMBER_GAP_1"].append(
                apply_terminal_gap(last_t, 1 if num_gap > 0 else -1)
            )

        # 2. Small +/-2 number gap
        if abs(num_gap) == 2:
            out["SMALL_NUMBER_GAP_2"].append(
                apply_terminal_gap(last_t, 2 if num_gap > 0 else -2)
            )

        # 3. Continue terminal gap
        if terminal_gap != 0:
            out["CONTINUE_LAST_TERMINAL_GAP"].append(
                apply_terminal_gap(last_t, terminal_gap)
            )

        # 4. Reverse terminal gap
        if terminal_gap != 0:
            out["REVERSE_LAST_TERMINAL_GAP"].append(
                apply_terminal_gap(last_t, -terminal_gap)
            )

        # 5. Repeat break
        repeat_count = 1
        for t in reversed(h_terms[:-1]):
            if t == last_t:
                repeat_count += 1
            else:
                break

        if repeat_count >= 2:
            out["TERMINAL_REPEAT_BREAK"].append(apply_terminal_gap(last_t, -1))
            out["TERMINAL_REPEAT_BREAK"].append(apply_terminal_gap(last_t, 1))

        # 6. Momentum / exhaustion
        gaps = [
            circular_terminal_gap(h_terms[i - 1], h_terms[i])
            for i in range(1, len(h_terms))
        ]

        last_5 = gaps[-5:]
        ups = sum(1 for g in last_5 if g > 0)
        downs = sum(1 for g in last_5 if g < 0)

        if len(last_5) >= 3:
            if ups >= 3:
                out["TERMINAL_UP_MOMENTUM"].append(apply_terminal_gap(last_t, 1))
            if downs >= 3:
                out["TERMINAL_DOWN_MOMENTUM"].append(apply_terminal_gap(last_t, -1))

        if len(last_5) >= 5:
            if ups >= 5:
                out["UP_EXHAUSTION_REVERSAL"].append(apply_terminal_gap(last_t, -1))
            if downs >= 5:
                out["DOWN_EXHAUSTION_REVERSAL"].append(apply_terminal_gap(last_t, 1))

        # 7. Constant gap
        if len(gaps) >= 3:
            g1, g2, g3 = gaps[-3:]
            if g1 == g2 == g3 and g1 != 0:
                out["CONSTANT_TERMINAL_GAP"].append(apply_terminal_gap(last_t, g1))

        # 8. ABAB oscillation
        if len(h_terms) >= 4:
            a, b, c, d = h_terms[-4:]
            if a == c and b == d and a != b:
                out["TERMINAL_OSCILLATION_ABAB"].append(a)

        # 9. Hot terminal in recent local window
        hot_window = h_terms[-13:]
        hot_counts = Counter(hot_window)
        hot_terminal, hot_count = hot_counts.most_common(1)[0]
        if hot_count >= 3:
            out["HOT_TERMINAL_RECENT_WINDOW"].append(hot_terminal)

        # 10. Cold recovery
        if len(h_terms) >= 10:
            recent_set = set(h_terms[-10:])
            cold = [t for t in range(10) if t not in recent_set]
            for t in cold[:2]:
                out["COLD_TERMINAL_RECOVERY"].append(t)

        return out

    # --------------------------------------------------------
    # Step 1: mini walk-forward test inside recent 13 numbers
    # --------------------------------------------------------
    trigger_stats = defaultdict(lambda: {"seen": 0, "hits": 0})

    for i in range(2, len(numbers)):
        history = numbers[:i]
        actual_terminal = terminals[i]

        candidates = trigger_candidates(history)

        for trigger_name, predicted_terminals in candidates.items():
            trigger_stats[trigger_name]["seen"] += 1
            if actual_terminal in predicted_terminals:
                trigger_stats[trigger_name]["hits"] += 1

    # --------------------------------------------------------
    # Step 2: dynamic weight from recent trigger performance
    # --------------------------------------------------------
    base_weights = {
        "CONSECUTIVE_NUMBER_GAP_1": 1.00,
        "SMALL_NUMBER_GAP_2": 0.90,
        "CONTINUE_LAST_TERMINAL_GAP": 0.75,
        "REVERSE_LAST_TERMINAL_GAP": 0.65,
        "TERMINAL_REPEAT_BREAK": 0.85,
        "TERMINAL_UP_MOMENTUM": 0.85,
        "TERMINAL_DOWN_MOMENTUM": 0.85,
        "UP_EXHAUSTION_REVERSAL": 0.95,
        "DOWN_EXHAUSTION_REVERSAL": 0.95,
        "CONSTANT_TERMINAL_GAP": 1.10,
        "TERMINAL_OSCILLATION_ABAB": 1.00,
        "HOT_TERMINAL_RECENT_WINDOW": 0.70,
        "COLD_TERMINAL_RECOVERY": 0.35,
    }

    def adaptive_weight(trigger_name: str) -> float:
        base = base_weights.get(trigger_name, 0.50)
        stats = trigger_stats.get(trigger_name)

        if not stats or stats["seen"] == 0:
            return base * 0.75

        seen = stats["seen"]
        hits = stats["hits"]
        hit_rate = hits / seen

        # small sample protection
        sample_factor = min(1.0, seen / 4)

        # baseline terminal chance approx 10%
        if hit_rate >= 0.50:
            multiplier = 1.50
        elif hit_rate >= 0.33:
            multiplier = 1.20
        elif hit_rate >= 0.20:
            multiplier = 1.00
        elif hit_rate > 0:
            multiplier = 0.75
        else:
            multiplier = 0.45

        return round(base * multiplier * (0.60 + 0.40 * sample_factor), 3)

    # --------------------------------------------------------
    # Step 3: current prediction using latest 13 numbers
    # --------------------------------------------------------
    current_candidates = trigger_candidates(numbers)

    for trigger_name, predicted_terminals in current_candidates.items():
        weight = adaptive_weight(trigger_name)

        for terminal in predicted_terminals:
            add_vote(
                terminal,
                weight,
                trigger_name,
                f"{trigger_name} fired. Adaptive weight={weight}. Recent stats={trigger_stats.get(trigger_name, {'seen': 0, 'hits': 0})}",
            )

    if not votes:
        return {
            "selected_terminals": [],
            "selected_numbers": [],
            "confidence": 0.0,
            "votes": {},
            "details": [],
            "trigger_stats": dict(trigger_stats),
            "reason": "No adaptive terminal trigger fired.",
        }

    total_score = sum(votes.values())
    ranked = votes.most_common()

    selected_terminals = [
        terminal
        for terminal, score in ranked[:max_terminals]
        if (score / total_score) >= min_confidence or len(ranked) == 1
    ]

    selected_numbers = []
    for terminal in selected_terminals:
        selected_numbers.extend(get_numbers_for_terminal(terminal))

    confidence = sum(votes[t] for t in selected_terminals) / total_score

    return {
        "selected_terminals": selected_terminals,
        "selected_numbers": sorted(selected_numbers),
        "confidence": round(confidence, 4),
        "votes": {terminal: round(score, 3) for terminal, score in ranked},
        "details": details,
        "trigger_stats": {k: dict(v) for k, v in trigger_stats.items()},
        "reason": "Adaptive recent-only terminal trigger vote completed.",
    }


def select_numbers_after_recent_outcome(recent_outcomes: list[int]) -> dict:
    """
    Takes recent outcomes where index 0 is latest and last index is oldest.

    Example:
        [24, 10, 19, 36, 2, 24, 9, 13, 29, 24, 29, 18, 8]

    Recent/latest outcome = 24

    Search from oldest -> latest.
    Whenever 24 is found, pick the number that came immediately after it
    in real chronological order.

    Result:
        24 -> 29, 13, 2, 36
    """

    if not recent_outcomes:
        return {
            "recent_outcome": None,
            "selected_numbers": [],
            "occurrences": [],
            "reason": "No recent outcomes provided.",
        }

    if len(recent_outcomes) < 2:
        return {
            "recent_outcome": recent_outcomes[0],
            "selected_numbers": [],
            "occurrences": [],
            "reason": "Need at least 2 outcomes.",
        }

    # Your list is latest -> oldest, so latest outcome is index 0
    recent_outcome = recent_outcomes[0]

    # Convert to chronological order: oldest -> latest
    chronological = list(reversed(recent_outcomes))

    selected_numbers = []
    occurrences = []

    for i in range(len(chronological) - 1):
        current_number = chronological[i]
        next_number = chronological[i + 1]

        if current_number == recent_outcome:
            selected_numbers.append(next_number)
            occurrences.append({
                "matched_number": current_number,
                "selected_after": next_number,
                "chronological_index": i,
            })

    # Remove duplicates but keep order
    unique_selected_numbers = []
    seen = set()

    for n in selected_numbers:
        if n not in seen:
            unique_selected_numbers.append(n)
            seen.add(n)

    return {
        "recent_outcome": recent_outcome,
        "selected_numbers": unique_selected_numbers,
        "occurrences": occurrences,
        "reason": f"Found {len(occurrences)} previous occurrence(s) of {recent_outcome}.",
    }

def get_column(number: int) -> str:
    if number == 0:
        return "ZERO (no column)"
    if not 0 <= number <= 36:
        raise ValueError("Number must be between 0 and 36.")

    remainder = number % 3

    if remainder == 1:
        return "1st Column"
    elif remainder == 2:
        return "2nd Column"
    else:
        return "3rd Column"

def get_street(number: int) -> int | None:
    if number == 0:
        return None
    if not 1 <= number <= 36:
        raise ValueError("Number must be between 0 and 36.")

    return ((number - 1) // 3) + 1

def get_numbers_for_column(column: str) -> list[int]:
    """
    Returns all numbers in a roulette column.
    """
    if column == "1st Column":
        return [1, 4, 7, 10, 13, 16, 19, 22, 25, 28, 31, 34]

    if column == "2nd Column":
        return [2, 5, 8, 11, 14, 17, 20, 23, 26, 29, 32, 35]

    if column == "3rd Column":
        return [3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 33, 36]

    return []


def get_numbers_for_street(street: int) -> list[int]:
    """
    Street 1 -> [1,2,3]
    Street 2 -> [4,5,6]
    ...
    Street 12 -> [34,35,36]
    """
    if street is None:
        return []

    start = (street - 1) * 3 + 1
    return [start, start + 1, start + 2]

def get_dozen(number: int) -> str:
    if number == 0:
        return "ZERO"
    if 1 <= number <= 12:
        return "1st Dozen"
    if 13 <= number <= 24:
        return "2nd Dozen"
    if 25 <= number <= 36:
        return "3rd Dozen"

    raise ValueError("Number must be between 0 and 36.")


def get_numbers_for_dozen(dozen: str) -> list[int]:
    if dozen == "1st Dozen":
        return list(range(1, 13))

    if dozen == "2nd Dozen":
        return list(range(13, 25))

    if dozen == "3rd Dozen":
        return list(range(25, 37))

    return []


def get_numbers_for_column_inside_dozen(column: str, dozen: str) -> list[int]:
    column_numbers = set(get_numbers_for_column(column))
    dozen_numbers = set(get_numbers_for_dozen(dozen))

    return sorted(column_numbers.intersection(dozen_numbers))


def select_numbers_after_recent_outcome_v3(recent_outcomes: list[int]) -> dict:
    """
    Uses ONLY latest two outcomes.

    Selection logic:
    - Current column inside current dozen
    - Previous column inside previous dozen
    - Current street numbers
    - Previous street numbers

    Does NOT add full dozen numbers.
    """

    if len(recent_outcomes) < 2:
        return {
            "recent_outcome": recent_outcomes[0] if recent_outcomes else None,
            "selected_numbers": [],
            "occurrences": [],
            "reason": "Not enough outcomes.",
        }

    current_number = recent_outcomes[0]
    previous_number = recent_outcomes[1]

    current_column = get_column(current_number)
    previous_column = get_column(previous_number)

    current_dozen = get_dozen(current_number)
    previous_dozen = get_dozen(previous_number)

    current_street = get_street(current_number)
    previous_street = get_street(previous_number)

    current_column_numbers = get_numbers_for_column_inside_dozen(current_column,current_dozen,)

    previous_column_numbers = get_numbers_for_column_inside_dozen(previous_column,previous_dozen,)

    current_street_numbers = get_numbers_for_street(current_street)
    previous_street_numbers = get_numbers_for_street(previous_street)

    selected_numbers = sorted(
        set(
            current_column_numbers
            + previous_column_numbers
            + current_street_numbers
            + previous_street_numbers
        )
    )

    occurrences = [
        {
            "previous_number": previous_number,
            "current_number": current_number,

            "previous_column": previous_column,
            "current_column": current_column,

            "previous_dozen": previous_dozen,
            "current_dozen": current_dozen,

            "previous_column_numbers_inside_dozen": previous_column_numbers,
            "current_column_numbers_inside_dozen": current_column_numbers,

            "previous_street": previous_street,
            "current_street": current_street,

            "previous_street_numbers": previous_street_numbers,
            "current_street_numbers": current_street_numbers,
        }
    ]

    return {
        "recent_outcome": current_number,
        "previous_outcome": previous_number,
        "selected_numbers": selected_numbers,
        "selected_count": len(selected_numbers),
        "occurrences": occurrences,
        "strategy_name": "CURRENT_PREVIOUS_COLUMN_IN_DOZEN_AND_STREET_SELECTION",
        "reason": (
            f"Selected current/previous column numbers inside their respected dozen "
            f"and current/previous street numbers for current ({current_number}) "
            f"and previous ({previous_number})."
        ),
    }


# def compare_attr(previous_value, current_value) -> str:
#     return "SAME" if previous_value == current_value else "DIFFERENT"


def select_numbers_after_recent_outcome_v4(recent_outcomes: list[int]) -> dict:
    """
    V4 strategy.

    Uses ONLY latest two outcomes.

    Input:
        recent_outcomes = latest -> oldest

    Selection logic:
        - Current column inside current dozen
        - Previous column inside previous dozen
        - Current street numbers
        - Previous street numbers

    Extra improvement:
        - Adds transition-state analysis:
            SAME/DIFFERENT dozen
            SAME/DIFFERENT column
            SAME/DIFFERENT street

    Example:
        recent_outcomes = [36, 27]

        current = 36
        previous = 27

        selected_numbers =
        [25, 26, 27, 30, 33, 34, 35, 36]
    """

    if len(recent_outcomes) < 2:
        return {
            "recent_outcome": recent_outcomes[0] if recent_outcomes else None,
            "previous_outcome": None,
            "selected_numbers": [],
            "selected_count": 0,
            "occurrences": [],
            "transition_state": None,
            "strategy_name": "CURRENT_PREVIOUS_TRANSITION_STATE_V4",
            "reason": "Not enough outcomes.",
        }

    current_number = recent_outcomes[0]
    previous_number = recent_outcomes[1]

    current_column = get_column(current_number)
    previous_column = get_column(previous_number)

    current_dozen = get_dozen(current_number)
    previous_dozen = get_dozen(previous_number)

    current_street = get_street(current_number)
    previous_street = get_street(previous_number)

    current_column_numbers = get_numbers_for_column_inside_dozen(
        current_column,
        current_dozen,
    )

    previous_column_numbers = get_numbers_for_column_inside_dozen(
        previous_column,
        previous_dozen,
    )

    current_street_numbers = get_numbers_for_street(current_street)
    previous_street_numbers = get_numbers_for_street(previous_street)

    selected_numbers = sorted(
        set(
            current_column_numbers
            + previous_column_numbers
            + current_street_numbers
            + previous_street_numbers
        )
    )

    dozen_transition = compare_attr(previous_dozen, current_dozen)
    column_transition = compare_attr(previous_column, current_column)
    street_transition = compare_attr(previous_street, current_street)

    transition_state = (
        f"DOZEN_{dozen_transition}|"
        f"COLUMN_{column_transition}|"
        f"STREET_{street_transition}"
    )

    occurrence = {
        "previous_number": previous_number,
        "current_number": current_number,

        "previous_dozen": previous_dozen,
        "current_dozen": current_dozen,
        "dozen_transition": dozen_transition,

        "previous_column": previous_column,
        "current_column": current_column,
        "column_transition": column_transition,

        "previous_street": previous_street,
        "current_street": current_street,
        "street_transition": street_transition,

        "previous_column_numbers_inside_dozen": previous_column_numbers,
        "current_column_numbers_inside_dozen": current_column_numbers,

        "previous_street_numbers": previous_street_numbers,
        "current_street_numbers": current_street_numbers,
    }

    return {
        "recent_outcome": current_number,
        "previous_outcome": previous_number,

        "selected_numbers": selected_numbers,
        "selected_count": len(selected_numbers),

        "transition_state": transition_state,
        "dozen_transition": dozen_transition,
        "column_transition": column_transition,
        "street_transition": street_transition,

        "occurrences": [occurrence],

        "strategy_name": "CURRENT_PREVIOUS_TRANSITION_STATE_V4",

        "reason": (
            f"Current={current_number}, Previous={previous_number}. "
            f"Transition={transition_state}. "
            f"Selected current/previous column-inside-dozen numbers "
            f"and current/previous street numbers."
        ),
    }

# def compare_attr(previous_value, current_value) -> str:
#     return "SAME" if previous_value == current_value else "DIFFERENT"


def select_numbers_after_recent_outcome_v5(recent_outcomes: list[int]) -> dict:
    """
    V5 strategy.

    Uses ONLY latest two outcomes.

    Input:
        recent_outcomes = latest -> oldest

    Selection logic:
        - Current column inside current dozen
        - Previous column inside previous dozen
        - Current street numbers
        - Previous street numbers

    Main V5 improvement:
        - Creates transition_key/fingerprint:
          previous_dozen-previous_column-previous_street
          ->
          current_dozen-current_column-current_street

    Example:
        recent_outcomes = [36, 27]

        previous = 27
        current = 36

        transition_key:
            D3_C3_S9 -> D3_C3_S12

        selected_numbers:
            [25, 26, 27, 30, 33, 34, 35, 36]
    """

    if len(recent_outcomes) < 2:
        return {
            "recent_outcome": recent_outcomes[0] if recent_outcomes else None,
            "previous_outcome": None,
            "selected_numbers": [],
            "selected_count": 0,
            "occurrences": [],
            "transition_key": None,
            "transition_state": None,
            "strategy_name": "TRANSITION_FINGERPRINT_V5",
            "reason": "Not enough outcomes.",
        }

    current_number = recent_outcomes[0]
    previous_number = recent_outcomes[1]

    current_column = get_column(current_number)
    previous_column = get_column(previous_number)

    current_dozen = get_dozen(current_number)
    previous_dozen = get_dozen(previous_number)

    current_street = get_street(current_number)
    previous_street = get_street(previous_number)

    current_column_numbers = get_numbers_for_column_inside_dozen(
        current_column,
        current_dozen,
    )

    previous_column_numbers = get_numbers_for_column_inside_dozen(
        previous_column,
        previous_dozen,
    )

    current_street_numbers = get_numbers_for_street(current_street)
    previous_street_numbers = get_numbers_for_street(previous_street)

    selected_numbers = sorted(
        set(
            current_column_numbers
            + previous_column_numbers
            + current_street_numbers
            + previous_street_numbers
        )
    )

    dozen_transition = compare_attr(previous_dozen, current_dozen)
    column_transition = compare_attr(previous_column, current_column)
    street_transition = compare_attr(previous_street, current_street)

    transition_state = (
        f"DOZEN_{dozen_transition}|"
        f"COLUMN_{column_transition}|"
        f"STREET_{street_transition}"
    )

    previous_fingerprint = (
        f"{previous_dozen}_"
        f"{previous_column}_"
        f"S{previous_street}"
    )

    current_fingerprint = (
        f"{current_dozen}_"
        f"{current_column}_"
        f"S{current_street}"
    )

    transition_key = f"{previous_fingerprint} -> {current_fingerprint}"

    occurrence = {
        "previous_number": previous_number,
        "current_number": current_number,

        "previous_fingerprint": previous_fingerprint,
        "current_fingerprint": current_fingerprint,
        "transition_key": transition_key,
        "transition_state": transition_state,

        "previous_dozen": previous_dozen,
        "current_dozen": current_dozen,
        "dozen_transition": dozen_transition,

        "previous_column": previous_column,
        "current_column": current_column,
        "column_transition": column_transition,

        "previous_street": previous_street,
        "current_street": current_street,
        "street_transition": street_transition,

        "previous_column_numbers_inside_dozen": previous_column_numbers,
        "current_column_numbers_inside_dozen": current_column_numbers,

        "previous_street_numbers": previous_street_numbers,
        "current_street_numbers": current_street_numbers,
    }

    return {
        "recent_outcome": current_number,
        "previous_outcome": previous_number,

        "selected_numbers": selected_numbers,
        "selected_count": len(selected_numbers),

        "transition_key": transition_key,
        "transition_state": transition_state,
        "previous_fingerprint": previous_fingerprint,
        "current_fingerprint": current_fingerprint,

        "dozen_transition": dozen_transition,
        "column_transition": column_transition,
        "street_transition": street_transition,

        "occurrences": [occurrence],

        # Important:
        # Use transition_key as strategy_name so reports group by transition state.
        "strategy_name": transition_key,

        "base_strategy_name": "TRANSITION_FINGERPRINT_V5",

        "reason": (
            f"V5 transition fingerprint strategy. "
            f"Previous={previous_number} ({previous_fingerprint}), "
            f"Current={current_number} ({current_fingerprint}), "
            f"Transition={transition_key}, "
            f"State={transition_state}. "
            f"Selected current/previous column-inside-dozen numbers "
            f"and current/previous street numbers."
        ),
    }

def compare_attr(previous_value, current_value) -> str:
    return "SAME" if previous_value == current_value else "DIFFERENT"


def safe_delta(previous_value, current_value):
    if previous_value is None or current_value is None:
        return None
    return current_value - previous_value


def classify_delta(delta) -> str:
    if delta is None:
        return "NA"
    if delta > 0:
        return "UP"
    if delta < 0:
        return "DOWN"
    return "SAME"


def is_zero(number: int) -> bool:
    return number == 0

def get_dozen_id(number: int) -> int | None:
    if number == 0:
        return None
    if 1 <= number <= 12:
        return 1
    if 13 <= number <= 24:
        return 2
    if 25 <= number <= 36:
        return 3
    raise ValueError("Number must be between 0 and 36.")


def get_column_id(number: int) -> int | None:
    if number == 0:
        return None
    if number % 3 == 1:
        return 1
    if number % 3 == 2:
        return 2
    return 3

def select_numbers_after_recent_outcome_v6(recent_outcomes: list[int]) -> dict:
    """
    V6 strategy.

    Uses ONLY latest two outcomes.

    Input:
        recent_outcomes = latest -> oldest

    Selection logic:
        - Current column inside current dozen
        - Previous column inside previous dozen
        - Current street numbers
        - Previous street numbers

    V6 improvement:
        Adds feature-based transition analysis:
        - same/different dozen
        - same/different column
        - same/different street
        - dozen delta
        - column delta
        - street delta
        - movement direction
        - zero flags
        - selection size bucket
    """

    if len(recent_outcomes) < 2:
        return {
            "recent_outcome": recent_outcomes[0] if recent_outcomes else None,
            "previous_outcome": None,
            "selected_numbers": [],
            "selected_count": 0,
            "occurrences": [],
            "transition_key": None,
            "feature_key": None,
            "strategy_name": "TRANSITION_FEATURE_STATE_V6",
            "reason": "Not enough outcomes.",
        }

    current_number = recent_outcomes[0]
    previous_number = recent_outcomes[1]

    current_column = get_column(current_number)
    previous_column = get_column(previous_number)

    current_dozen = get_dozen(current_number)
    previous_dozen = get_dozen(previous_number)

    current_street = get_street(current_number)
    previous_street = get_street(previous_number)

    current_column_numbers = get_numbers_for_column_inside_dozen(
        current_column,
        current_dozen,
    )

    previous_column_numbers = get_numbers_for_column_inside_dozen(
        previous_column,
        previous_dozen,
    )

    current_street_numbers = get_numbers_for_street(current_street)
    previous_street_numbers = get_numbers_for_street(previous_street)

    selected_numbers = sorted(
        set(
            current_column_numbers
            + previous_column_numbers
            + current_street_numbers
            + previous_street_numbers
        )
    )

    selected_count = len(selected_numbers)

    dozen_transition = compare_attr(previous_dozen, current_dozen)
    column_transition = compare_attr(previous_column, current_column)
    street_transition = compare_attr(previous_street, current_street)

    dozen_delta = safe_delta(
        get_dozen_id(previous_number),
        get_dozen_id(current_number),
    )

    column_delta = safe_delta(
        get_column_id(previous_number),
        get_column_id(current_number),
    )

    street_delta = safe_delta(previous_street, current_street)

    dozen_direction = classify_delta(dozen_delta)
    column_direction = classify_delta(column_delta)
    street_direction = classify_delta(street_delta)

    previous_zero = is_zero(previous_number)
    current_zero = is_zero(current_number)

    if selected_count <= 6:
        selection_size_bucket = "SMALL_1_6"
    elif selected_count <= 8:
        selection_size_bucket = "MEDIUM_7_8"
    elif selected_count <= 10:
        selection_size_bucket = "LARGE_9_10"
    else:
        selection_size_bucket = "VERY_LARGE_11_PLUS"

    previous_fingerprint = (
        f"D{get_dozen_id(previous_number)}_"
        f"C{get_column_id(previous_number)}_"
        f"S{previous_street}"
    )

    current_fingerprint = (
        f"D{get_dozen_id(current_number)}_"
        f"C{get_column_id(current_number)}_"
        f"S{current_street}"
    )

    transition_key = f"{previous_fingerprint} -> {current_fingerprint}"

    feature_key = (
        f"DOZEN_{dozen_transition}_DELTA_{dozen_delta}|"
        f"COLUMN_{column_transition}_DELTA_{column_delta}|"
        f"STREET_{street_transition}_DELTA_{street_delta}|"
        f"SIZE_{selection_size_bucket}|"
        f"PREV_ZERO_{previous_zero}|"
        f"CURR_ZERO_{current_zero}"
    )

    occurrence = {
        "previous_number": previous_number,
        "current_number": current_number,

        "previous_fingerprint": previous_fingerprint,
        "current_fingerprint": current_fingerprint,
        "transition_key": transition_key,
        "feature_key": feature_key,

        "previous_dozen": previous_dozen,
        "current_dozen": current_dozen,
        "dozen_transition": dozen_transition,
        "dozen_delta": dozen_delta,
        "dozen_direction": dozen_direction,

        "previous_column": previous_column,
        "current_column": current_column,
        "column_transition": column_transition,
        "column_delta": column_delta,
        "column_direction": column_direction,

        "previous_street": previous_street,
        "current_street": current_street,
        "street_transition": street_transition,
        "street_delta": street_delta,
        "street_direction": street_direction,

        "previous_zero": previous_zero,
        "current_zero": current_zero,

        "selection_size_bucket": selection_size_bucket,

        "previous_column_numbers_inside_dozen": previous_column_numbers,
        "current_column_numbers_inside_dozen": current_column_numbers,
        "previous_street_numbers": previous_street_numbers,
        "current_street_numbers": current_street_numbers,
    }

    return {
        "recent_outcome": current_number,
        "previous_outcome": previous_number,

        "selected_numbers": selected_numbers,
        "selected_count": selected_count,

        "transition_key": transition_key,
        "feature_key": feature_key,

        "previous_fingerprint": previous_fingerprint,
        "current_fingerprint": current_fingerprint,

        "dozen_transition": dozen_transition,
        "column_transition": column_transition,
        "street_transition": street_transition,

        "dozen_delta": dozen_delta,
        "column_delta": column_delta,
        "street_delta": street_delta,

        "dozen_direction": dozen_direction,
        "column_direction": column_direction,
        "street_direction": street_direction,

        "selection_size_bucket": selection_size_bucket,

        "occurrences": [occurrence],

        # Use feature_key if you want grouping by reusable behaviour.
        "strategy_name": feature_key,

        # Keep exact transition too, for debugging/reporting.
        "base_strategy_name": "TRANSITION_FEATURE_STATE_V6",

        "reason": (
            f"V6 feature-state strategy. "
            f"Previous={previous_number} ({previous_fingerprint}), "
            f"Current={current_number} ({current_fingerprint}), "
            f"Transition={transition_key}, "
            f"FeatureKey={feature_key}, "
            f"SelectedCount={selected_count}."
        ),
    }

def select_numbers_after_recent_outcome_v7(
    recent_outcomes: list[int],
    feature_stats: dict | None = None,
) -> dict:
    """
    V7 = V6 + feature quality filter.

    feature_stats optional format:
    {
        feature_key: {
            "attempts": 100,
            "wins": 35,
            "avg_losses_before_win": 2.1,
            "p90_losses_before_win": 5,
            "longest_losses_before_win": 8,
            "resolved_within_8_pct": 92.0,
        }
    }

    If feature_stats is not provided, V7 still returns selected numbers,
    but marks confidence as UNKNOWN.
    """

    base = select_numbers_after_recent_outcome_v6(recent_outcomes)

    selected_numbers = base.get("selected_numbers", [])
    selected_count = base.get("selected_count", 0)
    feature_key = base.get("feature_key")

    if not selected_numbers or not feature_key:
        base.update({
            "should_select": False,
            "confidence": "NO_SIGNAL",
            "quality_score": 0,
            "skip_reason": "No valid V6 selection.",
            "strategy_name": "TRANSITION_FEATURE_FILTER_V7",
        })
        return base

    stats = None
    if feature_stats:
        stats = feature_stats.get(feature_key)

    # --------------------------------------------------
    # 1. Hard safety filters
    # --------------------------------------------------
    if selected_count > 12:
        base.update({
            "should_select": False,
            "confidence": "SKIP",
            "quality_score": -100,
            "skip_reason": f"Too many selected numbers: {selected_count}.",
            "strategy_name": "TRANSITION_FEATURE_FILTER_V7_SKIP_TOO_MANY",
        })
        return base

    if selected_count < 4:
        base.update({
            "should_select": False,
            "confidence": "SKIP",
            "quality_score": -100,
            "skip_reason": f"Too few selected numbers: {selected_count}.",
            "strategy_name": "TRANSITION_FEATURE_FILTER_V7_SKIP_TOO_FEW",
        })
        return base

    # --------------------------------------------------
    # 2. If no history exists, allow but mark as unknown
    # --------------------------------------------------
    if not stats:
        base.update({
            "should_select": True,
            "confidence": "UNKNOWN_HISTORY",
            "quality_score": 0,
            "skip_reason": None,
            "strategy_name": feature_key,
            "base_strategy_name": "TRANSITION_FEATURE_FILTER_V7",
        })
        return base

    attempts = stats.get("attempts", 0)
    wins = stats.get("wins", 0)

    win_rate = (wins / attempts * 100) if attempts else 0

    avg_losses = stats.get("avg_losses_before_win", 999)
    p90_losses = stats.get("p90_losses_before_win")
    longest_losses = stats.get("longest_losses_before_win", 999)
    resolved_within_8_pct = stats.get("resolved_within_8_pct", 0)

    # --------------------------------------------------
    # 3. Low sample handling
    # --------------------------------------------------
    if attempts < 5:
        base.update({
            "should_select": True,
            "confidence": "LOW_SAMPLE",
            "quality_score": 0,
            "skip_reason": None,
            "strategy_name": feature_key,
            "base_strategy_name": "TRANSITION_FEATURE_FILTER_V7",
            "feature_history": stats,
        })
        return base

    # --------------------------------------------------
    # 4. Quality score
    # --------------------------------------------------
    quality_score = (
        win_rate
        + resolved_within_8_pct
        - (avg_losses * 8)
        - (p90_losses * 4)
        - (longest_losses * 2)
    )

    # --------------------------------------------------
    # 5. Skip bad states
    # --------------------------------------------------
    if longest_losses >= 10:
        should_select = False
        confidence = "SKIP_RISKY_LONG_DELAY"
        skip_reason = f"Historical longest losses too high: {longest_losses}."

    elif p90_losses >= 8:
        should_select = False
        confidence = "SKIP_RISKY_P90"
        skip_reason = f"Historical P90 losses too high: {p90_losses}."

    elif resolved_within_8_pct < 75:
        should_select = False
        confidence = "SKIP_LOW_RESOLUTION"
        skip_reason = f"Resolved within 8 too low: {resolved_within_8_pct:.2f}%."

    elif quality_score < 40:
        should_select = False
        confidence = "SKIP_LOW_QUALITY"
        skip_reason = f"Quality score too low: {quality_score:.2f}."

    else:
        should_select = True
        skip_reason = None

        if quality_score >= 100:
            confidence = "HIGH"
        elif quality_score >= 70:
            confidence = "MEDIUM"
        else:
            confidence = "LOW"

    base.update({
        "should_select": should_select,
        "confidence": confidence,
        "quality_score": round(quality_score, 2),
        "skip_reason": skip_reason,
        "strategy_name": feature_key if should_select else f"SKIPPED_{feature_key}",
        "base_strategy_name": "TRANSITION_FEATURE_FILTER_V7",
        "feature_history": stats,
    })

    if not should_select:
        base["selected_numbers"] = []
        base["selected_count"] = 0

    return base

def select_numbers_after_recent_outcome_vx(recent_outcomes: list[int]) -> dict:
    """
    Uses ONLY latest two outcomes.

    Selection logic:
    - Current column inside current dozen
    - Previous column inside previous dozen
    - Current street numbers
    - Previous street numbers

    Does NOT add full dozen numbers.
    """

    if len(recent_outcomes) < 2:
        return {
            "recent_outcome": recent_outcomes[0] if recent_outcomes else None,
            "selected_numbers": [],
            "occurrences": [],
            "reason": "Not enough outcomes.",
        }

    current_number = recent_outcomes[0]
    previous_number = recent_outcomes[1]

    current_column = get_column(current_number)
    previous_column = get_column(previous_number)

    current_dozen = get_dozen(current_number)
    previous_dozen = get_dozen(previous_number)

    current_street = get_street(current_number)
    previous_street = get_street(previous_number)

    current_column_numbers = get_numbers_for_column_inside_dozen(current_column,current_dozen,)

    previous_column_numbers = get_numbers_for_column_inside_dozen(previous_column,previous_dozen,)

    current_street_numbers = get_numbers_for_street(current_street)
    previous_street_numbers = get_numbers_for_street(previous_street)

    selected_numbers = sorted(
        set(
            current_column_numbers
            + previous_column_numbers
            + current_street_numbers
            + previous_street_numbers
        )
    )

    occurrences = [
        {
            "previous_number": previous_number,
            "current_number": current_number,

            "previous_column": previous_column,
            "current_column": current_column,

            "previous_dozen": previous_dozen,
            "current_dozen": current_dozen,

            "previous_column_numbers_inside_dozen": previous_column_numbers,
            "current_column_numbers_inside_dozen": current_column_numbers,

            "previous_street": previous_street,
            "current_street": current_street,

            "previous_street_numbers": previous_street_numbers,
            "current_street_numbers": current_street_numbers,
        }
    ]

    return {
        "recent_outcome": current_number,
        "previous_outcome": previous_number,
        "selected_numbers": selected_numbers,
        "selected_count": len(selected_numbers),
        "occurrences": occurrences,
        "strategy_name": "CURRENT_PREVIOUS_COLUMN_IN_DOZEN_AND_STREET_SELECTION",
        "reason": (
            f"Selected current/previous column numbers inside their respected dozen "
            f"and current/previous street numbers for current ({current_number}) "
            f"and previous ({previous_number})."
        ),
    }

def select_numbers_after_recent_outcome_v8(
    recent_outcomes: list[int],
    feature_stats: dict | None = None,
) -> dict:
    """
    V8 final-balanced filter.

    Rules:
    - 1 to 8 numbers + no history  -> allow
    - 9 to 10 numbers + no history -> skip
    - 11+ numbers                  -> always skip
    - known bad history            -> skip
    - known good history           -> allow
    """

    base = select_numbers_after_recent_outcome_v6(recent_outcomes)

    selected_numbers = base.get("selected_numbers", [])
    selected_count = base.get("selected_count", 0)
    feature_key = base.get("feature_key")

    if not selected_numbers or not feature_key:
        base.update({
            "should_select": False,
            "confidence": "NO_SIGNAL",
            "quality_score": 0,
            "skip_reason": "No valid V6 selection.",
            "strategy_name": "TRANSITION_FEATURE_FILTER_V8_NO_SIGNAL",
        })
        return base

    # --------------------------------------------------
    # 1. Always skip very large selections
    # --------------------------------------------------
    if selected_count >= 11:
        base.update({
            "should_select": False,
            "confidence": "SKIP_VERY_LARGE_SELECTION",
            "quality_score": -50,
            "skip_reason": f"Very large selection skipped: {selected_count} numbers.",
            "strategy_name": f"SKIPPED_{feature_key}",
            "base_strategy_name": "TRANSITION_FEATURE_FILTER_V8",
        })
        base["selected_numbers"] = []
        base["selected_count"] = 0
        return base

    # --------------------------------------------------
    # 2. No history handling
    # --------------------------------------------------
    stats = feature_stats.get(feature_key) if feature_stats else None

    if not stats:
        if selected_count <= 8:
            base.update({
                "should_select": True,
                "confidence": "ALLOW_COMPACT_NO_HISTORY",
                "quality_score": 0,
                "skip_reason": None,
                "strategy_name": feature_key,
                "base_strategy_name": "TRANSITION_FEATURE_FILTER_V8",
            })
            return base

        base.update({
            "should_select": False,
            "confidence": "SKIP_NO_HISTORY_LARGE",
            "quality_score": 0,
            "skip_reason": f"No history and selection too large: {selected_count}.",
            "strategy_name": f"SKIPPED_{feature_key}",
            "base_strategy_name": "TRANSITION_FEATURE_FILTER_V8",
        })
        base["selected_numbers"] = []
        base["selected_count"] = 0
        return base

    # --------------------------------------------------
    # 3. Historical stats filter
    # --------------------------------------------------
    attempts = stats.get("attempts", 0)
    wins = stats.get("wins", 0)

    win_rate = stats.get(
        "win_rate",
        (wins / attempts * 100) if attempts else 0,
    )

    avg_losses = stats.get("avg_losses_before_win", 999)
    p90_losses = stats.get("p90_losses_before_win")
    longest_losses = stats.get("longest_losses_before_win", 999)
    resolved_within_8_pct = stats.get("resolved_within_8_pct", 0)

    safe_p90 = p90_losses if p90_losses is not None else avg_losses

    quality_score = (
        win_rate
        + resolved_within_8_pct
        - (avg_losses * 8)
        - (safe_p90 * 4)
        - (longest_losses * 2)
    )

    if attempts < 3:
        should_select = selected_count <= 8
        confidence = "LOW_HISTORY_ALLOW_COMPACT" if should_select else "SKIP_LOW_HISTORY_LARGE"
        skip_reason = None if should_select else f"Low history and selection too large: {selected_count}."

    elif longest_losses >= 9:
        should_select = False
        confidence = "SKIP_LONGEST_LOSS_RISK"
        skip_reason = f"Historical longest losses too high: {longest_losses}."

    elif p90_losses is not None and p90_losses >= 7:
        should_select = False
        confidence = "SKIP_P90_RISK"
        skip_reason = f"Historical P90 losses too high: {p90_losses}."

    elif win_rate < 20:
        should_select = False
        confidence = "SKIP_LOW_WIN_RATE"
        skip_reason = f"Historical win rate too low: {win_rate:.2f}%."

    elif resolved_within_8_pct < 75:
        should_select = False
        confidence = "SKIP_LOW_RESOLVE_8"
        skip_reason = f"Resolve<=8 too low: {resolved_within_8_pct:.2f}%."

    elif quality_score < 35:
        should_select = False
        confidence = "SKIP_LOW_QUALITY"
        skip_reason = f"Quality score too low: {quality_score:.2f}."

    else:
        should_select = True
        skip_reason = None

        if quality_score >= 100:
            confidence = "HIGH"
        elif quality_score >= 70:
            confidence = "MEDIUM"
        else:
            confidence = "LOW"

    base.update({
        "should_select": should_select,
        "confidence": confidence,
        "quality_score": round(quality_score, 2),
        "skip_reason": skip_reason,
        "feature_history": stats,
        "strategy_name": feature_key if should_select else f"SKIPPED_{feature_key}",
        "base_strategy_name": "TRANSITION_FEATURE_FILTER_V8",
    })

    if not should_select:
        base["selected_numbers"] = []
        base["selected_count"] = 0

    return base