from collections import Counter, defaultdict, deque
from pathlib import Path
import csv

from short_run_deviation_engine.calculation_based import (
    cal_based_numbers,
    cal_based_numbers_1,
)
from terminal_analysis.loader import load_spin_groups
from terminal_analysis.logger_utils import setup_logger
from terminal_analysis.models import SpinGroup
from terminal_analysis.report_paths import get_next_run_id


CSV_PATH = Path(
    "/Users/rahkumar32/Documents/00_RAHUL_KUMAR/TECH_PERS/DEV_MZN/"
    "data_analysis/data/lightning_roulette_live.csv"
)

MIN_GROUP_SIZE = 1

collected_losses = []
number_and_count_after_win = []


def analyse_number_position_frequency(
    losses_data,
    output_file="position_analysis_5.csv",
):
    """
    Analyse which numbers appeared at each position inside loss streaks.

    Example:
        [12, 7, 30]

    Position 0 -> 12
    Position 1 -> 7
    Position 2 -> 30
    """

    number_lists = [
        item
        for item in losses_data
        if isinstance(item, list)
    ]

    position_counter = defaultdict(Counter)

    for numbers in number_lists:
        for index, number in enumerate(numbers):
            position_counter[index][number] += 1

    with open(output_file, "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow(
            [
                "position_index",
                "number",
                "appear_count",
            ]
        )

        for position_index in sorted(position_counter):
            for number, count in position_counter[
                position_index
            ].most_common():
                writer.writerow(
                    [
                        position_index,
                        number,
                        count,
                    ]
                )

    print(f"Analysis written to {output_file}")

    return position_counter


def analyse_number_after_losses(
    data,
    output_file="number_after_losses_5.csv",
):
    """
    Analyse which winning number appeared after a given number of losses.

    Expected data format:
        [
            [winning_number, losses_before_win],
            ...
        ]
    """

    counter = Counter()

    for item in data:
        if not isinstance(item, (list, tuple)):
            continue

        if len(item) != 2:
            continue

        number, losses = item
        counter[(losses, number)] += 1

    with open(output_file, "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow(
            [
                "after_No_of_losses",
                "number",
                "total_appeared",
            ]
        )

        for (losses, number), total in sorted(
            counter.items()
        ):
            writer.writerow(
                [
                    losses,
                    number,
                    total,
                ]
            )

    print(f"Analysis written to {output_file}")

    return counter


def is_back_fill_group(result_or_group) -> bool:
    return (
        str(result_or_group.source)
        .strip()
        .lower()
        == "back_fill"
    )


def analyse_each_group(group: SpinGroup, idx: int):
    return analyse_group_internal(group, idx)


def analyse_group_internal(
    group: SpinGroup,
    idx: int,
):
    spins = [
        row["number"]
        for row in group.rows
    ]

    recent_outcomes = deque(maxlen=13)
    recent_outcomes_to_process = deque(maxlen=2)

    selected_number_to_bet: list[int] = []

    current_losses_before_win = 0
    current_loss_outcomes: list[int] = []

    total_wins = 0
    total_losses = 0
    total_predictions = 0

    maximum_group_losses = 0

    # Number of completed wins before the maximum loss streak started.
    maximum_loss_after_wins = 0

    maximum_loss_outcomes: list[int] = []
    maximum_loss_selected_numbers: list[int] = []

    all_win_details: list[dict] = []
    all_loss_streak_details: list[dict] = []

    losses_before_each_win = set()

    try_to_found_count = 0
    gap = 1

    for spin_index, current_outcome in enumerate(
        spins,
        start=1,
    ):
        print(
            f"Next CURRENT outcome {current_outcome}"
        )

        recent_outcomes.append(current_outcome)
        recent_outcomes_to_process.appendleft(
            current_outcome
        )

        if len(recent_outcomes) < 2:
            continue

        # Stop the current selection after 15 consecutive misses.
        if current_losses_before_win >= 15:
            print(
                "All Losses accepted - recalculate | "
                f"Losses={current_losses_before_win} | "
                f"Completed wins before streak={total_wins}"
            )

            loss_streak_detail = {
                "streak_length": current_losses_before_win,
                "after_wins": total_wins,
                "missed_outcomes": (
                    current_loss_outcomes.copy()
                ),
                "selected_numbers": (
                    selected_number_to_bet.copy()
                ),
                "resolved_by_win": False,
                "stopped_at_limit": True,
            }

            all_loss_streak_details.append(
                loss_streak_detail
            )

            collected_losses.append(
                current_loss_outcomes.copy()
            )
            collected_losses.append(gap)

            selected_number_to_bet = []
            current_losses_before_win = 0
            current_loss_outcomes = []

        if not selected_number_to_bet:
            print(
                "== Need to select Numbers == "
                f"recent numbers "
                f"{list(recent_outcomes_to_process)}"
            )

            selected_number_to_bet = (
                cal_based_numbers_1(
                    list(
                        recent_outcomes_to_process
                    ),
                    idx,
                )
            )

            if selected_number_to_bet:
                print(
                    "Before trigger found total spin "
                    f"taken = {try_to_found_count}"
                )

                print(
                    "New selected numbers = "
                    f"{selected_number_to_bet}"
                )

                try_to_found_count = 0
            else:
                try_to_found_count += 1

            # The current spin created the signal.
            # Prediction evaluation starts from the next spin.
            continue

        total_predictions += 1

        print(
            "Under Betting process selected Numbers "
            f"{selected_number_to_bet}"
        )

        if current_outcome in selected_number_to_bet:
            total_wins += 1

            losses_before_each_win.add(
                current_losses_before_win
            )

            win_detail = {
                "win_number": total_wins,
                "spin_index": spin_index,
                "winning_outcome": current_outcome,
                "losses_before_win": (
                    current_losses_before_win
                ),
                "selected_numbers": (
                    selected_number_to_bet.copy()
                ),
                "missed_outcomes": (
                    current_loss_outcomes.copy()
                ),
            }

            all_win_details.append(win_detail)

            if current_losses_before_win > 0:
                loss_streak_detail = {
                    "streak_length": (
                        current_losses_before_win
                    ),
                    "after_wins": total_wins - 1,
                    "missed_outcomes": (
                        current_loss_outcomes.copy()
                    ),
                    "selected_numbers": (
                        selected_number_to_bet.copy()
                    ),
                    "resolved_by_win": True,
                    "winning_outcome": (
                        current_outcome
                    ),
                    "win_number": total_wins,
                    "stopped_at_limit": False,
                }

                all_loss_streak_details.append(
                    loss_streak_detail
                )

                collected_losses.append(
                    current_loss_outcomes.copy()
                )

            number_and_count_after_win.append(
                [
                    current_outcome,
                    current_losses_before_win,
                ]
            )

            print(
                f"WIN #{total_wins} | "
                f"After {current_losses_before_win} "
                f"losses | "
                f"Outcome={current_outcome} | "
                f"Maximum group losses="
                f"{maximum_group_losses}"
            )

            selected_number_to_bet = []
            current_losses_before_win = 0
            current_loss_outcomes = []
            gap += 1

        else:
            total_losses += 1
            current_losses_before_win += 1

            current_loss_outcomes.append(
                current_outcome
            )

            if (
                current_losses_before_win
                > maximum_group_losses
            ):
                maximum_group_losses = (
                    current_losses_before_win
                )

                maximum_loss_after_wins = total_wins

                maximum_loss_outcomes = (
                    current_loss_outcomes.copy()
                )

                maximum_loss_selected_numbers = (
                    selected_number_to_bet.copy()
                )

            print(
                "LOSS | "
                f"Current consecutive misses="
                f"{current_losses_before_win} | "
                f"Maximum group misses="
                f"{maximum_group_losses}"
            )

    # Record a loss streak still active at the end of the group.
    if current_loss_outcomes:
        ending_loss_detail = {
            "streak_length": (
                current_losses_before_win
            ),
            "after_wins": total_wins,
            "missed_outcomes": (
                current_loss_outcomes.copy()
            ),
            "selected_numbers": (
                selected_number_to_bet.copy()
            ),
            "resolved_by_win": False,
            "stopped_at_limit": False,
            "ended_with_group": True,
        }

        all_loss_streak_details.append(
            ending_loss_detail
        )

        collected_losses.append(
            current_loss_outcomes.copy()
        )

    maximum_loss_win_detail = None

    for win_detail in all_win_details:
        if (
            win_detail["losses_before_win"]
            == maximum_group_losses
        ):
            maximum_loss_win_detail = win_detail
            break

    group_summary = {
        "group_name": group.group_name,
        "group_source": getattr(
            group,
            "source",
            None,
        ),
        "total_spins": len(spins),
        "total_predictions": total_predictions,
        "total_wins": total_wins,
        "total_losses": total_losses,
        "maximum_consecutive_losses": (
            maximum_group_losses
        ),
        "maximum_loss_after_wins": (
            maximum_loss_after_wins
        ),
        "maximum_loss_outcomes": (
            maximum_loss_outcomes
        ),
        "maximum_loss_selected_numbers": (
            maximum_loss_selected_numbers
        ),
        "maximum_loss_win_detail": (
            maximum_loss_win_detail
        ),
        "ending_unresolved_losses": (
            current_losses_before_win
        ),
        "all_win_details": all_win_details,
        "all_loss_streak_details": (
            all_loss_streak_details
        ),
    }

    return (
        losses_before_each_win,
        collected_losses,
        number_and_count_after_win,
        group_summary,
    )


def print_group_summary(
    working_group: int,
    group_summary: dict,
):
    print(
        f"\n========== GROUP "
        f"{working_group} SUMMARY =========="
    )

    print(
        f"Group name                   : "
        f"{group_summary['group_name']}"
    )

    print(
        f"Total spins                  : "
        f"{group_summary['total_spins']}"
    )

    print(
        f"Total prediction attempts    : "
        f"{group_summary['total_predictions']}"
    )

    print(
        f"Total wins                   : "
        f"{group_summary['total_wins']}"
    )

    print(
        f"Total losses                 : "
        f"{group_summary['total_losses']}"
    )

    print(
        f"Maximum consecutive misses   : "
        f"{group_summary['maximum_consecutive_losses']}"
    )

    print(
        f"Maximum misses started after : "
        f"{group_summary['maximum_loss_after_wins']} "
        f"completed wins"
    )

    print(
        "Selected numbers during max : "
        f"{group_summary[
            'maximum_loss_selected_numbers'
        ]}"
    )

    print(
        "Outcomes during max misses   : "
        f"{group_summary[
            'maximum_loss_outcomes'
        ]}"
    )

    print(
        f"Unresolved losses at end     : "
        f"{group_summary[
            'ending_unresolved_losses'
        ]}"
    )

    maximum_loss_win_detail = group_summary[
        "maximum_loss_win_detail"
    ]

    if maximum_loss_win_detail:
        print(
            "Maximum loss resolved by     : "
            f"WIN #"
            f"{maximum_loss_win_detail['win_number']} "
            f"with outcome "
            f"{maximum_loss_win_detail[
                'winning_outcome'
            ]}"
        )
    elif (
        group_summary[
            "maximum_consecutive_losses"
        ]
        > 0
    ):
        print(
            "Maximum loss resolved by     : "
            "No win before reset/group end"
        )

    print("\nAll win details:")

    all_win_details = group_summary[
        "all_win_details"
    ]

    if not all_win_details:
        print(
            "No wins found in this group."
        )
    else:
        for win in all_win_details:
            print(
                f"WIN #{win['win_number']:3} | "
                f"Spin={win['spin_index']:4} | "
                f"Outcome={win['winning_outcome']:2} | "
                f"Losses before win="
                f"{win['losses_before_win']:2} | "
                f"Selected="
                f"{win['selected_numbers']} | "
                f"Missed="
                f"{win['missed_outcomes']}"
            )

    print("\nAll loss streak details:")

    loss_streaks = group_summary[
        "all_loss_streak_details"
    ]

    if not loss_streaks:
        print(
            "No loss streaks found in this group."
        )
    else:
        for streak_number, streak in enumerate(
            loss_streaks,
            start=1,
        ):
            if streak.get("resolved_by_win"):
                resolution = (
                    f"resolved by WIN "
                    f"#{streak['win_number']} "
                    f"outcome="
                    f"{streak['winning_outcome']}"
                )
            elif streak.get("stopped_at_limit"):
                resolution = (
                    "selection reset at loss limit"
                )
            else:
                resolution = (
                    "not resolved before group end"
                )

            print(
                f"STREAK #{streak_number:3} | "
                f"Losses="
                f"{streak['streak_length']:2} | "
                f"Started after "
                f"{streak['after_wins']:3} wins | "
                f"{resolution} | "
                f"Missed="
                f"{streak['missed_outcomes']}"
            )

    print(
        "==============================================\n"
    )


def print_group_rankings(
    all_group_summaries: list[dict],
):
    print(
        "\n========== GROUP MAXIMUM MISS RANKING =========="
    )

    ranked_groups = sorted(
        all_group_summaries,
        key=lambda summary: (
            summary[
                "maximum_consecutive_losses"
            ],
            summary["total_losses"],
            summary["total_wins"],
        ),
        reverse=True,
    )

    for rank, summary in enumerate(
        ranked_groups,
        start=1,
    ):
        print(
            f"Rank {rank:4} | "
            f"Group="
            f"{summary['group_number']:4} | "
            f"Name={summary['group_name']} | "
            f"Max misses="
            f"{summary[
                'maximum_consecutive_losses'
            ]:2} | "
            f"After wins="
            f"{summary[
                'maximum_loss_after_wins'
            ]:3} | "
            f"Total wins="
            f"{summary['total_wins']:3} | "
            f"Total losses="
            f"{summary['total_losses']:3}"
        )

    print(
        "=================================================\n"
    )


def print_existing_top_results(
    all_results: list[set],
):
    group_rankings = []

    for group_number, numbers in enumerate(
        all_results,
        start=1,
    ):
        top5 = sorted(
            numbers,
            reverse=True,
        )[:5]

        print(
            f"Group {group_number:3}: "
            f"{len(numbers):2} values -> "
            f"Top 5: {top5}"
        )

        highest = (
            max(numbers)
            if numbers
            else -1
        )

        group_rankings.append(
            (
                highest,
                group_number,
                top5,
            )
        )

    print("-----------------------------------")
    print("Top 8 Groups With Highest Values")

    group_rankings.sort(reverse=True)

    for (
        highest,
        group_number,
        top5,
    ) in group_rankings[:8]:
        print(
            f"Group {group_number:3}: "
            f"Highest={highest:2} | "
            f"Top5={top5}"
        )

    print("===================================\n")


def main(idx: int):
    global collected_losses
    global number_and_count_after_win

    # Reset data for every strategy/index run.
    collected_losses = []
    number_and_count_after_win = []

    run_id = get_next_run_id()
    logger = setup_logger(run_id)

    groups = load_spin_groups(
        CSV_PATH,
        logger,
    )

    all_results = []
    all_group_summaries = []

    working_group = 0

    for group in groups:
        working_group += 1

        if len(group.rows) < MIN_GROUP_SIZE:
            logger.info(
                f"Skipping {group.group_name} "
                f"because group size "
                f"{len(group.rows)} "
                f"< MIN_GROUP_SIZE "
                f"{MIN_GROUP_SIZE}"
            )
            continue

        (
            result,
            collected_losses_1,
            wins_after_losses,
            group_summary,
        ) = analyse_each_group(
            group,
            idx,
        )

        all_results.append(result)

        group_summary["group_number"] = (
            working_group
        )

        all_group_summaries.append(
            group_summary
        )

        print_group_summary(
            working_group,
            group_summary,
        )

    print(
        f"\n========== INDEX {idx} FINAL RESULTS =========="
    )

    analyse_number_position_frequency(
        collected_losses,
        f"position_analysis_{idx}.csv",
    )

    analyse_number_after_losses(
        number_and_count_after_win,
        f"wining_analysis_{idx}.csv",
    )

    print_existing_top_results(
        all_results
    )

    print_group_rankings(
        all_group_summaries
    )

    if all_group_summaries:
        overall_max_group = max(
            all_group_summaries,
            key=lambda summary: summary[
                "maximum_consecutive_losses"
            ],
        )

        print(
            "\n========== OVERALL MAXIMUM MISS =========="
        )

        print(
            f"Index                       : {idx}"
        )

        print(
            "Group number                : "
            f"{overall_max_group['group_number']}"
        )

        print(
            "Group name                  : "
            f"{overall_max_group['group_name']}"
        )

        print(
            "Maximum consecutive misses  : "
            f"{overall_max_group[
                'maximum_consecutive_losses'
            ]}"
        )

        print(
            "Maximum misses started after: "
            f"{overall_max_group[
                'maximum_loss_after_wins'
            ]} wins"
        )

        print(
            "Selected numbers            : "
            f"{overall_max_group[
                'maximum_loss_selected_numbers'
            ]}"
        )

        print(
            "Missed outcomes             : "
            f"{overall_max_group[
                'maximum_loss_outcomes'
            ]}"
        )

        print(
            "Total wins in group         : "
            f"{overall_max_group['total_wins']}"
        )

        print(
            "Total losses in group       : "
            f"{overall_max_group['total_losses']}"
        )

        print(
            "==========================================\n"
        )


if __name__ == "__main__":
    for index in range(0, 1):
        main(index)