import logging
import math
import sys
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

CSV_PATH = Path(
    "/Users/rahkumar32/Documents/00_RAHUL_KUMAR/TECH_PERS/DEV_MZN/data_analysis/data/lightning_roulette_live.csv"
)

NUMBER_COLUMN = "number"
SOURCE_COLUMN = "source"
SETTLED_AT_COLUMN = "settled_at"

LOG_DIR = Path("logs")
MIN_GROUP_SIZE = 20


@dataclass
class SpinGroup:
    group_name: str
    source: str
    start_settled_at: str
    end_settled_at: str
    rows: list[dict]


def get_next_log_file() -> Path:
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    existing = list(LOG_DIR.glob("recent_run_*.log"))
    max_run = 0

    for file in existing:
        try:
            run_no = int(file.stem.replace("recent_run_", ""))
            max_run = max(max_run, run_no)
        except ValueError:
            continue

    return LOG_DIR / f"recent_run_{max_run + 1}.log"


def setup_logger() -> logging.Logger:
    log_file = get_next_log_file()

    logger = logging.getLogger("roulette_terminal_group_backtest")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    file_handler = logging.FileHandler(log_file, mode="w")
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    logger.info(f"Log file created: {log_file.resolve()}")
    return logger


def get_terminal(n: int) -> int:
    return n % 10


def expected_next_decreasing_terminal(last_two_outcomes):
    if len(last_two_outcomes) < 2:
        return None

    t1 = get_terminal(last_two_outcomes[-2])
    t2 = get_terminal(last_two_outcomes[-1])

    high = max(t1, t2)
    low = min(t1, t2)

    if high - low == 1:
        return low - 1 if low > 0 else 9

    return None


def get_numbers_for_terminal(terminal: int) -> list[int]:
    if terminal is None:
        return []

    if not (0 <= terminal <= 9):
        raise ValueError("Terminal must be between 0 and 9.")

    return [n for n in range(37) if n % 10 == terminal]


def normalize_source_name(source: str) -> str:
    return str(source).strip().lower().replace(" ", "_")


def percentile(values: list[int], pct_value: float):
    if not values:
        return None

    values = sorted(values)
    index = math.ceil((pct_value / 100) * len(values)) - 1
    index = max(0, min(index, len(values) - 1))

    return values[index]


def pct(value: int, total: int) -> float:
    return (value / total * 100) if total else 0.0


def load_spin_groups(logger: logging.Logger) -> list[SpinGroup]:
    df = pd.read_csv(CSV_PATH, dtype=str, low_memory=False)

    required_columns = [NUMBER_COLUMN, SOURCE_COLUMN, SETTLED_AT_COLUMN]
    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}. "
            f"Available columns: {list(df.columns)}"
        )

    original_rows = len(df)

    df = df[df[NUMBER_COLUMN].astype(str).str.strip().str.lower() != "done"]
    df[NUMBER_COLUMN] = pd.to_numeric(df[NUMBER_COLUMN], errors="coerce")
    df = df.dropna(subset=[NUMBER_COLUMN])
    df[NUMBER_COLUMN] = df[NUMBER_COLUMN].astype(int)

    # VERY IMPORTANT:
    # CSV top row is latest, bottom row is oldest.
    # Reverse ONCE into chronological order.
    # Do NOT sort by settled_at or source.
    df = df.iloc[::-1].reset_index(drop=True)

    logger.info(f"CSV path: {CSV_PATH}")
    logger.info(f"Original rows: {original_rows}")
    logger.info(f"Valid rows after cleanup: {len(df)}")
    logger.info("Rows reversed once: oldest -> latest")
    logger.info("No sorting by settled_at or source has been applied.")

    groups = []
    source_group_counter = Counter()

    current_source = None
    current_rows = []

    for _, row in df.iterrows():
        row_source = str(row[SOURCE_COLUMN]).strip()

        row_data = {
            "number": int(row[NUMBER_COLUMN]),
            "source": row_source,
            "settled_at": str(row[SETTLED_AT_COLUMN]),
        }

        if current_source is None:
            current_source = row_source
            current_rows = [row_data]
            continue

        if row_source != current_source:
            source_group_counter[normalize_source_name(current_source)] += 1

            group_base_name = normalize_source_name(current_source)
            group_name = f"{group_base_name}_{source_group_counter[group_base_name]}"

            groups.append(
                SpinGroup(
                    group_name=group_name,
                    source=current_source,
                    start_settled_at=current_rows[0]["settled_at"],
                    end_settled_at=current_rows[-1]["settled_at"],
                    rows=current_rows,
                )
            )

            current_source = row_source
            current_rows = [row_data]
        else:
            current_rows.append(row_data)

    if current_rows:
        source_group_counter[normalize_source_name(current_source)] += 1

        group_base_name = normalize_source_name(current_source)
        group_name = f"{group_base_name}_{source_group_counter[group_base_name]}"

        groups.append(
            SpinGroup(
                group_name=group_name,
                source=current_source,
                start_settled_at=current_rows[0]["settled_at"],
                end_settled_at=current_rows[-1]["settled_at"],
                rows=current_rows,
            )
        )

    logger.info(f"Total source-sequence groups created: {len(groups)}")

    for group in groups[:10]:
        logger.info(
            f"Group preview: {group.group_name} | "
            f"source={group.source} | "
            f"rows={len(group.rows)} | "
            f"start={group.start_settled_at} | "
            f"end={group.end_settled_at}"
        )

    return groups


def analyse_group(group: SpinGroup, logger: logging.Logger) -> dict:
    spins = [row["number"] for row in group.rows]

    last_two = deque(maxlen=2)

    numbers_to_bet = []
    active_terminal = None
    consecutive_losses = 0

    total_bets = 0
    total_wins = 0
    total_losses = 0

    max_loss_streak = 0
    max_loss_streak_terminal = None
    max_loss_streak_numbers = []

    loss_streak_distribution = Counter()
    terminal_loss_distribution = defaultdict(Counter)
    terminal_bets = Counter()
    terminal_wins = Counter()

    terminal_wins_within_2_losses = Counter()
    terminal_wins_within_4_losses = Counter()
    terminal_wins_within_6_losses = Counter()
    terminal_wins_within_8_losses = Counter()
    terminal_wins_within_10_losses = Counter()

    for index, current_outcome in enumerate(spins):
        last_two.append(current_outcome)

        if len(last_two) < 2:
            continue

        if len(numbers_to_bet) > 1:
            total_bets += 1
            terminal_bets[active_terminal] += 1

            if current_outcome in numbers_to_bet:
                total_wins += 1
                terminal_wins[active_terminal] += 1

                loss_streak_distribution[consecutive_losses] += 1
                terminal_loss_distribution[active_terminal][consecutive_losses] += 1

                if consecutive_losses <= 2:
                    terminal_wins_within_2_losses[active_terminal] += 1
                if consecutive_losses <= 4:
                    terminal_wins_within_4_losses[active_terminal] += 1
                if consecutive_losses <= 6:
                    terminal_wins_within_6_losses[active_terminal] += 1
                if consecutive_losses <= 8:
                    terminal_wins_within_8_losses[active_terminal] += 1
                if consecutive_losses <= 10:
                    terminal_wins_within_10_losses[active_terminal] += 1

                consecutive_losses = 0
                numbers_to_bet = []
                active_terminal = None

            else:
                total_losses += 1
                consecutive_losses += 1

                if consecutive_losses > max_loss_streak:
                    max_loss_streak = consecutive_losses
                    max_loss_streak_terminal = active_terminal
                    max_loss_streak_numbers = numbers_to_bet.copy()

        else:
            terminal_to_bet = expected_next_decreasing_terminal(list(last_two))

            if terminal_to_bet is None:
                continue

            numbers_to_bet = get_numbers_for_terminal(terminal_to_bet)
            active_terminal = terminal_to_bet

    terminal_summary_rows = []

    for terminal in sorted(terminal_bets):
        bets = terminal_bets[terminal]
        wins = terminal_wins[terminal]

        loss_values = []
        for loss_count, times in terminal_loss_distribution[terminal].items():
            loss_values.extend([loss_count] * times)

        terminal_summary_rows.append(
            {
                "terminal": terminal,
                "numbers": get_numbers_for_terminal(terminal),
                "bets": bets,
                "wins": wins,
                "win_rate": pct(wins, bets),
                "avg_loss": sum(loss_values) / len(loss_values) if loss_values else 0,
                "median_loss": percentile(loss_values, 50),
                "p75_loss": percentile(loss_values, 75),
                "p90_loss": percentile(loss_values, 90),
                "p95_loss": percentile(loss_values, 95),
                "max_loss": max(loss_values) if loss_values else 0,
                "within_8_count": terminal_wins_within_8_losses[terminal],
                "within_8_pct": pct(terminal_wins_within_8_losses[terminal], wins),
                "within_10_pct": pct(terminal_wins_within_10_losses[terminal], wins),
            }
        )

    ranked_best = sorted(
        terminal_summary_rows,
        key=lambda r: (
            -r["within_8_pct"],
            r["p90_loss"] if r["p90_loss"] is not None else 999,
            r["max_loss"],
            -r["win_rate"],
        ),
    )

    ranked_risky = sorted(
        terminal_summary_rows,
        key=lambda r: (
            r["within_8_pct"],
            -(r["p90_loss"] if r["p90_loss"] is not None else 0),
            -r["max_loss"],
        ),
    )

    return {
        "group_name": group.group_name,
        "source": group.source,
        "start_settled_at": group.start_settled_at,
        "end_settled_at": group.end_settled_at,
        "spins": len(spins),
        "total_bets": total_bets,
        "total_wins": total_wins,
        "total_losses": total_losses,
        "win_rate": pct(total_wins, total_bets),
        "max_loss_streak": max_loss_streak,
        "max_loss_streak_terminal": max_loss_streak_terminal,
        "max_loss_streak_numbers": max_loss_streak_numbers,
        "loss_streak_distribution": dict(loss_streak_distribution),
        "terminal_loss_distribution": {
            terminal: dict(counter)
            for terminal, counter in terminal_loss_distribution.items()
        },
        "terminal_summary_rows": terminal_summary_rows,
        "best_terminal": ranked_best[0] if ranked_best else None,
        "risky_terminal": ranked_risky[0] if ranked_risky else None,
    }


def print_group_report(logger: logging.Logger, result: dict):
    logger.info("")
    logger.info("====================================================")
    logger.info(f"GROUP REPORT: {result['group_name']}")
    logger.info("====================================================")
    logger.info(f"Source: {result['source']}")
    logger.info(f"Start settled_at: {result['start_settled_at']}")
    logger.info(f"End settled_at: {result['end_settled_at']}")
    logger.info(f"Spins in group: {result['spins']}")
    logger.info(f"Total bets checked: {result['total_bets']}")
    logger.info(f"Total wins: {result['total_wins']}")
    logger.info(f"Total losses: {result['total_losses']}")
    logger.info(f"Win rate: {result['win_rate']:.2f}%")
    logger.info(f"Max loss streak: {result['max_loss_streak']}")

    if result["max_loss_streak_terminal"] is not None:
        logger.info(
            f"Max loss terminal: {result['max_loss_streak_terminal']} -> "
            f"{result['max_loss_streak_numbers']}"
        )

    best = result["best_terminal"]
    risky = result["risky_terminal"]

    if best:
        logger.info(
            f"Best terminal to focus: {best['terminal']} -> {best['numbers']} | "
            f"Win<=8={best['within_8_pct']:.2f}% | "
            f"P90Loss={best['p90_loss']} | "
            f"MaxLoss={best['max_loss']} | "
            f"WinRate={best['win_rate']:.2f}%"
        )

    if risky:
        logger.info(
            f"Risky terminal to be careful: {risky['terminal']} -> {risky['numbers']} | "
            f"Win<=8={risky['within_8_pct']:.2f}% | "
            f"P90Loss={risky['p90_loss']} | "
            f"MaxLoss={risky['max_loss']} | "
            f"WinRate={risky['win_rate']:.2f}%"
        )

    logger.info("")
    logger.info("Terminal-wise performance:")
    logger.info(
        "Terminal | Numbers | Bets | Wins | WinRate | "
        "AvgLoss | Median | P75 | P90 | P95 | MaxLoss | Win<=8"
    )

    for row in result["terminal_summary_rows"]:
        logger.info(
            f"{row['terminal']} | {row['numbers']} | "
            f"{row['bets']} | {row['wins']} | "
            f"{row['win_rate']:.2f}% | "
            f"{row['avg_loss']:.2f} | "
            f"{row['median_loss']} | "
            f"{row['p75_loss']} | "
            f"{row['p90_loss']} | "
            f"{row['p95_loss']} | "
            f"{row['max_loss']} | "
            f"{row['within_8_count']}/{row['wins']} "
            f"({row['within_8_pct']:.2f}%)"
        )


def print_master_summary(logger: logging.Logger, results: list[dict]):
    logger.info("")
    logger.info("####################################################")
    logger.info("MASTER GROUP SUMMARY")
    logger.info("####################################################")
    logger.info(
        "Group | Source | Spins | Bets | Wins | Losses | WinRate | "
        "MaxLoss | BestTerminal | RiskyTerminal | Start | End"
    )

    for r in results:
        best = r["best_terminal"]
        risky = r["risky_terminal"]

        best_text = (
            f"{best['terminal']} {best['numbers']} Win<=8={best['within_8_pct']:.2f}%"
            if best else "NA"
        )

        risky_text = (
            f"{risky['terminal']} {risky['numbers']} Win<=8={risky['within_8_pct']:.2f}%"
            if risky else "NA"
        )

        logger.info(
            f"{r['group_name']} | {r['source']} | {r['spins']} | "
            f"{r['total_bets']} | {r['total_wins']} | {r['total_losses']} | "
            f"{r['win_rate']:.2f}% | {r['max_loss_streak']} | "
            f"{best_text} | {risky_text} | "
            f"{r['start_settled_at']} | {r['end_settled_at']}"
        )


def main():
    logger = setup_logger()
    groups = load_spin_groups(logger)

    all_results = []

    for group in groups:
        if len(group.rows) < MIN_GROUP_SIZE:
            logger.info(
                f"Skipping {group.group_name} because group size "
                f"{len(group.rows)} < MIN_GROUP_SIZE {MIN_GROUP_SIZE}"
            )
            continue

        result = analyse_group(group, logger)
        all_results.append(result)
        print_group_report(logger, result)

    print_master_summary(logger, all_results)


if __name__ == "__main__":
    main()