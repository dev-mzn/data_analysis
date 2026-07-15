import pandas as pd
from collections import defaultdict, Counter
from pathlib import Path

CSV_PATH = Path("/Users/rahkumar32/Documents/00_RAHUL_KUMAR/TECH_PERS/DEV_MZN/data_analysis/data/lightning_roulette_live.csv")
NUMBER_COLUMN = "number"

CONTEXT_LEN = 3
MIN_HISTORY = 2
MIN_CONFIDENCE = 0.30
UNIT = 1

def dozen(n):
    if n == 0:
        return "ZERO"
    if 1 <= n <= 12:
        return "D1"
    if 13 <= n <= 24:
        return "D2"
    return "D3"

def column(n):
    if n == 0:
        return "ZERO"
    if n % 3 == 1:
        return "C1"
    if n % 3 == 2:
        return "C2"
    return "C3"

def cell(n):
    if n == 0:
        return "ZERO"
    return dozen(n) + column(n)

def numbers_in_cell(cell_name):
    if cell_name == "ZERO":
        return [0]

    d = cell_name[:2]
    c = cell_name[2:]

    if d == "D1":
        nums = range(1, 13)
    elif d == "D2":
        nums = range(13, 25)
    else:
        nums = range(25, 37)

    return [n for n in nums if column(n) == c]

def loss_run_distribution(bets_only):
    runs = []
    current = 0

    for r in bets_only:
        if r["result"] == "LOSS":
            current += 1
        elif r["result"] == "WIN":
            runs.append(current)
            current = 0

    if current > 0:
        runs.append(current)

    return Counter(runs)

def main():
    df = pd.read_csv(CSV_PATH, dtype=str, low_memory=False)

    if NUMBER_COLUMN not in df.columns:
        raise ValueError(f"Column '{NUMBER_COLUMN}' not found. Available columns: {list(df.columns)}")

    df = df[df[NUMBER_COLUMN].astype(str).str.strip().str.lower() != "done"]
    df[NUMBER_COLUMN] = pd.to_numeric(df[NUMBER_COLUMN], errors="coerce")
    df = df.dropna(subset=[NUMBER_COLUMN])
    df[NUMBER_COLUMN] = df[NUMBER_COLUMN].astype(int)

    # bottom is oldest, so reverse top-to-bottom CSV into oldest -> latest
    spins = df[NUMBER_COLUMN].tolist()[::-1]
    cells = [cell(n) for n in spins]

    transition_memory = defaultdict(Counter)

    all_rows = []
    bet_rows = []

    bets = 0
    wins = 0
    losses = 0
    profit = 0

    current_loss_streak = 0
    max_loss_streak = 0

    losses_between_wins = []
    losses_since_last_win = 0

    two_win_cycles = []
    wins_in_cycle = 0
    losses_in_two_win_cycle = 0

    for i in range(CONTEXT_LEN, len(spins)):
        context = tuple(cells[i - CONTEXT_LEN:i])
        actual_number = spins[i]
        actual_cell = cells[i]

        history = transition_memory.get(context, Counter())
        total_history = sum(history.values())

        bet_cell = "NO_BET"
        confidence = 0
        result = "NO_BET"
        reason = ""
        stake = 0
        pnl = 0

        if total_history < MIN_HISTORY:
            reason = f"SKIP_NOT_ENOUGH_HISTORY_{total_history}"
        else:
            predicted_cell, predicted_count = history.most_common(1)[0]
            confidence = predicted_count / total_history

            if predicted_cell == "ZERO":
                reason = "SKIP_PREDICTED_ZERO"
            elif confidence < MIN_CONFIDENCE:
                reason = f"SKIP_LOW_CONFIDENCE_{confidence:.2f}"
            else:
                bet_cell = predicted_cell
                reason = "BET"
                bet_numbers = numbers_in_cell(bet_cell)
                stake = len(bet_numbers) * UNIT
                bets += 1

                if actual_number in bet_numbers:
                    result = "WIN"
                    wins += 1
                    pnl = (35 * UNIT) - ((stake - UNIT))
                    profit += pnl

                    losses_between_wins.append(losses_since_last_win)
                    losses_since_last_win = 0

                    wins_in_cycle += 1
                    if wins_in_cycle == 2:
                        two_win_cycles.append(losses_in_two_win_cycle)
                        wins_in_cycle = 0
                        losses_in_two_win_cycle = 0

                    current_loss_streak = 0

                else:
                    result = "LOSS"
                    losses += 1
                    pnl = -stake
                    profit += pnl

                    current_loss_streak += 1
                    max_loss_streak = max(max_loss_streak, current_loss_streak)

                    losses_since_last_win += 1
                    losses_in_two_win_cycle += 1

        row = {
            "spin_index": i + 1,
            "actual_number": actual_number,
            "actual_cell": actual_cell,
            "context": " > ".join(context),
            "total_history": total_history,
            "bet_to": bet_cell,
            "confidence": round(confidence, 4),
            "result": result,
            "reason": reason,
            "stake": stake,
            "pnl": pnl,
            "running_profit": profit,
            "current_loss_streak_only_bets": current_loss_streak
        }

        all_rows.append(row)

        if result in ("WIN", "LOSS"):
            bet_number = len(bet_rows) + 1
            row_bet = row.copy()
            row_bet["bet_number"] = bet_number
            bet_rows.append(row_bet)

        # learn only after result
        transition_memory[context][actual_cell] += 1

    win_pct = (wins / bets * 100) if bets else 0
    avg_profit = (profit / bets) if bets else 0

    loss_dist = loss_run_distribution(bet_rows)

    print("========== BACKTEST SUMMARY ==========")
    print(f"Total valid spins: {len(spins)}")
    print(f"Oldest spin: {spins[0]}")
    print(f"Latest spin: {spins[-1]}")
    print("--------------------------------------")
    print(f"Context length: {CONTEXT_LEN}")
    print(f"Minimum history: {MIN_HISTORY}")
    print(f"Minimum confidence: {MIN_CONFIDENCE}")
    print("--------------------------------------")
    print(f"Total betting decisions: {len(all_rows)}")
    print(f"Total real bets: {bets}")
    print(f"NO_BET rows: {len(all_rows) - bets}")
    print(f"Wins: {wins}")
    print(f"Losses: {losses}")
    print(f"Win %: {win_pct:.2f}%")
    print(f"Profit: {profit} units")
    print(f"Average profit per bet: {avg_profit:.3f}")
    print(f"Max losing streak ONLY REAL BETS: {max_loss_streak}")
    print()

    print("========== LOSS RUN DISTRIBUTION ==========")
    for loss_count in sorted(loss_dist):
        print(f"{loss_count} losses before win/end: {loss_dist[loss_count]} times")

    print()
    print("========== LOSSES BETWEEN EACH WIN ==========")
    print(losses_between_wins)

    print()
    print("========== LOSSES REQUIRED TO GET EVERY 2 WINS ==========")
    print(two_win_cycles)

    output_dir = CSV_PATH.parent

    all_output = output_dir / "roulette_backtest_all_spins.csv"
    bets_output = output_dir / "roulette_backtest_bets_only.csv"
    loss_dist_output = output_dir / "roulette_loss_distribution.csv"

    pd.DataFrame(all_rows).to_csv(all_output, index=False)
    pd.DataFrame(bet_rows).to_csv(bets_output, index=False)

    pd.DataFrame(
        [{"losses_before_win": k, "occurrences": v} for k, v in sorted(loss_dist.items())]
    ).to_csv(loss_dist_output, index=False)

    print()
    print(f"All spins output saved to: {all_output}")
    print(f"Bets only output saved to: {bets_output}")
    print(f"Loss distribution saved to: {loss_dist_output}")

if __name__ == "__main__":
    main()