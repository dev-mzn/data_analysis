from collections import Counter, defaultdict
from pathlib import Path
import csv
import statistics

from terminal_analysis.models import SpinGroup
from terminal_analysis.loader import load_spin_groups
from terminal_analysis.logger_utils import setup_logger
from terminal_analysis.report_paths import get_next_run_id


CSV_PATH = Path(
    "/Users/rahkumar32/Documents/00_RAHUL_KUMAR/TECH_PERS/DEV_MZN/data_analysis/data/lightning_roulette_live.csv"
)

OUTPUT_DIR = Path("trigger_terminal_analysis")

MIN_GROUP_SIZE = 1
CHASE_LIMIT = 15


def get_terminal_numbers(terminal: int) -> list[int]:
    if not 0 <= terminal <= 9:
        raise ValueError("Terminal must be between 0 and 9.")

    if terminal == 0:
        return [0, 10, 20, 30]

    return list(range(terminal, 37, 10))


def analyse_group(
    group: SpinGroup,
    trigger_number: int,
    terminal: int,
    chase_limit: int,
):
    spins = [row["number"] for row in group.rows]

    terminal_numbers = get_terminal_numbers(terminal)

    chase_active = False
    losses_before_win = 0

    wins = []
    loss_positions = []
    expired_chases = []

    for spin_index, current_outcome in enumerate(spins):

        if not chase_active:
            if current_outcome == trigger_number:
                chase_active = True
                losses_before_win = 0
            continue

        if current_outcome in terminal_numbers:
            wins.append({
                "trigger_number": trigger_number,
                "terminal": terminal,
                "terminal_numbers": "|".join(map(str, terminal_numbers)),
                "winning_number": current_outcome,
                "losses_before_win": losses_before_win,
                "spin_index": spin_index,
                "group_name": group.group_name,
            })

            chase_active = False
            losses_before_win = 0

        else:
            loss_positions.append({
                "trigger_number": trigger_number,
                "terminal": terminal,
                "terminal_numbers": "|".join(map(str, terminal_numbers)),
                "loss_position": losses_before_win,
                "loss_number": current_outcome,
                "spin_index": spin_index,
                "group_name": group.group_name,
            })

            losses_before_win += 1

            if losses_before_win >= chase_limit:
                expired_chases.append({
                    "trigger_number": trigger_number,
                    "terminal": terminal,
                    "terminal_numbers": "|".join(map(str, terminal_numbers)),
                    "losses_reached": chase_limit,
                    "spin_index": spin_index,
                    "group_name": group.group_name,
                })

                chase_active = False
                losses_before_win = 0

    return wins, loss_positions, expired_chases


def write_csv(rows, output_file):
    output_file.parent.mkdir(parents=True, exist_ok=True)

    if not rows:
        with open(output_file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["no_data"])
        return

    fieldnames = list(rows[0].keys())

    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_winning_analysis(wins, output_file):
    counter = Counter()

    for row in wins:
        counter[(row["losses_before_win"], row["winning_number"])] += 1

    rows = []

    for (losses, number), total in sorted(counter.items()):
        rows.append({
            "after_No_of_losses": losses,
            "number": number,
            "total_appeared": total,
        })

    write_csv(rows, output_file)


def write_position_analysis(loss_positions, output_file):
    counter = defaultdict(Counter)

    for row in loss_positions:
        counter[row["loss_position"]][row["loss_number"]] += 1

    rows = []

    for position in sorted(counter):
        for number, count in counter[position].most_common():
            rows.append({
                "position_index": position,
                "number": number,
                "appear_count": count,
            })

    write_csv(rows, output_file)


def build_survival_summary(wins):
    number_losses = defaultdict(list)

    for row in wins:
        number_losses[row["winning_number"]].append(row["losses_before_win"])

    rows = []

    for number, losses in sorted(number_losses.items()):
        total = len(losses)

        def pct_within(limit):
            return round(
                sum(1 for loss in losses if loss <= limit) / total * 100,
                2,
            )

        rows.append({
            "number": number,
            "total_wins": total,
            "avg_losses_before_win": round(sum(losses) / total, 2),
            "median_losses_before_win": statistics.median(losses),
            "min_losses": min(losses),
            "max_losses": max(losses),
            "hit_within_2_pct": pct_within(2),
            "hit_within_4_pct": pct_within(4),
            "hit_within_6_pct": pct_within(6),
            "hit_within_8_pct": pct_within(8),
            "hit_within_10_pct": pct_within(10),
            "hit_within_15_pct": pct_within(15),
        })

    rows.sort(
        key=lambda r: (
            -r["hit_within_4_pct"],
            r["avg_losses_before_win"],
            -r["total_wins"],
        )
    )

    return rows


def write_survival_summary(wins, output_file):
    rows = build_survival_summary(wins)
    write_csv(rows, output_file)


def write_ranking_by_loss(wins, output_file):
    counter = Counter()

    for row in wins:
        counter[(row["losses_before_win"], row["winning_number"])] += 1

    rows = []

    for loss_position in range(CHASE_LIMIT + 1):
        numbers_for_loss = []

        for (loss, number), count in counter.items():
            if loss == loss_position:
                numbers_for_loss.append((number, count))

        numbers_for_loss.sort(key=lambda x: x[1], reverse=True)

        rank = 1
        for number, count in numbers_for_loss:
            rows.append({
                "current_loss_position": loss_position,
                "rank": rank,
                "number": number,
                "appeared_count": count,
            })
            rank += 1

    write_csv(rows, output_file)


def write_readme(folder, trigger_number, terminal):
    terminal_numbers = get_terminal_numbers(terminal)

    readme_file = folder / "README.txt"

    with open(readme_file, "w") as f:
        f.write(f"Trigger Number: {trigger_number}\n")
        f.write(f"Terminal: {terminal}\n")
        f.write(f"Terminal Numbers: {terminal_numbers}\n")
        f.write(f"Chase Limit: {CHASE_LIMIT}\n\n")

        f.write("How to read files:\n\n")
        f.write("summary.csv = best file for analysis.\n")
        f.write("winning_analysis.csv = number count by losses before win.\n")
        f.write("position_analysis.csv = losing numbers seen at each loss position.\n")
        f.write("ranking_by_loss.csv = strongest numbers at each loss position.\n")
        f.write("raw_wins.csv = every individual win event.\n")
        f.write("expired_chases.csv = chase reached max losses without win.\n")


def analyse_trigger_terminal(groups, trigger_number, terminal):
    all_wins = []
    all_loss_positions = []
    all_expired = []

    for group in groups:
        if len(group.rows) < MIN_GROUP_SIZE:
            continue

        wins, loss_positions, expired = analyse_group(
            group=group,
            trigger_number=trigger_number,
            terminal=terminal,
            chase_limit=CHASE_LIMIT,
        )

        all_wins.extend(wins)
        all_loss_positions.extend(loss_positions)
        all_expired.extend(expired)

    folder = (
        OUTPUT_DIR
        / f"Trigger_{trigger_number:02d}"
        / f"Terminal_{terminal}"
    )

    folder.mkdir(parents=True, exist_ok=True)

    write_survival_summary(all_wins, folder / "summary.csv")
    write_winning_analysis(all_wins, folder / "winning_analysis.csv")
    write_position_analysis(all_loss_positions, folder / "position_analysis.csv")
    write_ranking_by_loss(all_wins, folder / "ranking_by_loss.csv")
    write_csv(all_wins, folder / "raw_wins.csv")
    write_csv(all_expired, folder / "expired_chases.csv")
    write_readme(folder, trigger_number, terminal)

    summary_rows = build_survival_summary(all_wins)

    best_number = summary_rows[0]["number"] if summary_rows else ""
    best_avg_loss = summary_rows[0]["avg_losses_before_win"] if summary_rows else ""
    best_hit_4 = summary_rows[0]["hit_within_4_pct"] if summary_rows else ""

    return {
        "trigger_number": trigger_number,
        "terminal": terminal,
        "terminal_numbers": "|".join(map(str, get_terminal_numbers(terminal))),
        "total_wins": len(all_wins),
        "expired_chases": len(all_expired),
        "best_number": best_number,
        "best_number_avg_loss": best_avg_loss,
        "best_number_hit_within_4_pct": best_hit_4,
        "folder": str(folder),
    }


def write_master_summary(rows):
    output_file = OUTPUT_DIR / "MASTER_SUMMARY.csv"
    write_csv(rows, output_file)
    print(f"Master summary written to {output_file}")


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    run_id = get_next_run_id()
    logger = setup_logger(run_id)

    groups = load_spin_groups(CSV_PATH, logger)

    master_rows = []

    for trigger_number in range(37):
        for terminal in range(10):
            print(
                f"Running Trigger={trigger_number}, "
                f"Terminal={terminal}, "
                f"Numbers={get_terminal_numbers(terminal)}"
            )

            row = analyse_trigger_terminal(
                groups=groups,
                trigger_number=trigger_number,
                terminal=terminal,
            )

            master_rows.append(row)

    write_master_summary(master_rows)

    print("All trigger-terminal analysis completed.")


if __name__ == "__main__":
    main()