from models import AnalysisResult


class ReportGenerator:
    def __init__(self, logger):
        self.logger = logger

    def print_group_report(self, result: AnalysisResult):
        self.logger.info("")
        self.logger.info("====================================================")
        self.logger.info(f"GROUP REPORT: {result.group_name}")
        self.logger.info("====================================================")

        self.logger.info(f"Source: {result.source}")
        self.logger.info(f"Start settled_at: {result.start_settled_at}")
        self.logger.info(f"End settled_at: {result.end_settled_at}")
        self.logger.info(f"Spins in group: {result.spins}")

        self.logger.info(f"Selections generated: {result.prediction_signals}")
        self.logger.info(f"Spin attempts evaluated: {result.spin_attempts_evaluated}")
        self.logger.info(f"Wins: {result.successful_predictions}")
        self.logger.info(f"Losses: {result.missed_spin_attempts}")
        self.logger.info(f"Win rate per evaluated spin: {result.prediction_success_rate:.2f}%")
        self.logger.info(f"Average spins until win: {result.avg_spins_until_hit:.2f}")
        self.logger.info(f"Average losses before win: {result.avg_losses_before_win:.2f}")
        self.logger.info(f"Longest losses before win: {result.longest_losses_before_win}")

        if result.longest_delay_selection_group is not None:
            self.logger.info(
                f"Longest delay selection: {result.longest_delay_selection_group} -> "
                f"{result.longest_delay_numbers}"
            )

        self.logger.info("")
        self.logger.info("Losses-before-win distribution:")
        if result.losses_before_win_distribution:
            for losses, count in sorted(result.losses_before_win_distribution.items()):
                self.logger.info(f"{losses} losses before win -> {count} time(s)")
        else:
            self.logger.info("No wins recorded.")

        if result.best_selection:
            b = result.best_selection
            self.logger.info("")
            self.logger.info(
                f"Best selection group: {b.selection_group} -> {b.selected_numbers} | "
                f"Resolved<=8={b.resolved_within_8_pct:.2f}% "
                f"(Base={b.baseline_within_8_pct:.2f}%, "
                f"Edge={b.edge_within_8_vs_baseline:+.2f}%) | "
                f"P90LossesBeforeWin={b.p90_losses_before_win} | "
                f"LongestLossesBeforeWin={b.longest_losses_before_win} | "
                f"WinRate={b.prediction_success_rate:.2f}% "
                f"(Base={b.baseline_hit_rate:.2f}%, "
                f"Edge={b.edge_vs_baseline:+.2f}%)"
            )

        if result.risky_selection:
            r = result.risky_selection
            self.logger.info(
                f"Risky selection group: {r.selection_group} -> {r.selected_numbers} | "
                f"Resolved<=8={r.resolved_within_8_pct:.2f}% "
                f"(Base={r.baseline_within_8_pct:.2f}%, "
                f"Edge={r.edge_within_8_vs_baseline:+.2f}%) | "
                f"P90LossesBeforeWin={r.p90_losses_before_win} | "
                f"LongestLossesBeforeWin={r.longest_losses_before_win} | "
                f"WinRate={r.prediction_success_rate:.2f}% "
                f"(Base={r.baseline_hit_rate:.2f}%, "
                f"Edge={r.edge_vs_baseline:+.2f}%)"
            )

        self.logger.info("")
        self.logger.info("Selection-wise performance:")
        self.logger.info(
            "SelectionGroup | Numbers | Attempts | Wins | Losses | WinRate | "
            "Baseline | Edge | AvgLossesBeforeWin | Median | P75 | P90 | P95 | "
            "Longest | Resolved<=8 | Base<=8 | Edge<=8 | Resolved<=10"
        )

        for row in result.selection_results:
            self.logger.info(
                f"{row.selection_group} | {row.selected_numbers} | "
                f"{row.spin_attempts} | {row.successful_predictions} | "
                f"{row.missed_spin_attempts} | "
                f"{row.prediction_success_rate:.2f}% | "
                f"{row.baseline_hit_rate:.2f}% | "
                f"{row.edge_vs_baseline:+.2f}% | "
                f"{row.avg_losses_before_win:.2f} | "
                f"{row.median_losses_before_win} | "
                f"{row.p75_losses_before_win} | "
                f"{row.p90_losses_before_win} | "
                f"{row.p95_losses_before_win} | "
                f"{row.longest_losses_before_win} | "
                f"{row.resolved_within_8_count}/{row.successful_predictions} "
                f"({row.resolved_within_8_pct:.2f}%) | "
                f"{row.baseline_within_8_pct:.2f}% | "
                f"{row.edge_within_8_vs_baseline:+.2f}% | "
                f"{row.resolved_within_10_pct:.2f}%"
            )

    def print_master_summary(self, results: list[AnalysisResult]):
        self.logger.info("")
        self.logger.info("####################################################")
        self.logger.info("MASTER GROUP SUMMARY")
        self.logger.info("####################################################")

        self.logger.info(
            "Group | Source | Spins | Selections | Attempts | Wins | "
            "Losses | WinRate | AvgLossesBeforeWin | LongestLossesBeforeWin | "
            "BestSelection | RiskySelection | Start | End"
        )

        for r in results:
            best_text = "NA"
            risky_text = "NA"

            if r.best_selection:
                b = r.best_selection
                best_text = (
                    f"{b.selection_group} {b.selected_numbers} "
                    f"Edge<=8={b.edge_within_8_vs_baseline:+.2f}%"
                )

            if r.risky_selection:
                rt = r.risky_selection
                risky_text = (
                    f"{rt.selection_group} {rt.selected_numbers} "
                    f"Edge<=8={rt.edge_within_8_vs_baseline:+.2f}%"
                )

            self.logger.info(
                f"{r.group_name} | {r.source} | {r.spins} | "
                f"{r.prediction_signals} | {r.spin_attempts_evaluated} | "
                f"{r.successful_predictions} | {r.missed_spin_attempts} | "
                f"{r.prediction_success_rate:.2f}% | "
                f"{r.avg_losses_before_win:.2f} | "
                f"{r.longest_losses_before_win} | "
                f"{best_text} | {risky_text} | "
                f"{r.start_settled_at} | {r.end_settled_at}"
            )