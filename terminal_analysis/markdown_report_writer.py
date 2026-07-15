from datetime import datetime
from collections import Counter, defaultdict

from models import AnalysisResult
from report_paths import get_markdown_report_file


class MarkdownReportWriter:
    def __init__(self, run_id: str, csv_path, report_type: str, title: str):
        self.run_id = run_id
        self.csv_path = csv_path
        self.report_type = report_type
        self.title = title
        self.report_file = get_markdown_report_file(run_id, report_type)

    def write(self, results: list[AnalysisResult]) -> None:
        content = []

        content.append(f"# {self.title}")
        content.append("")
        content.append(f"**Run ID:** `{self.run_id}`")
        content.append(f"**Generated At:** `{datetime.now().isoformat(timespec='seconds')}`")
        content.append(f"**CSV Path:** `{self.csv_path}`")
        content.append(f"**Report Type:** `{self.report_type}`")
        content.append("")

        content.extend(self._executive_summary(results))
        content.extend(self._loss_distribution_summary(results))
        content.extend(self._group_summary(results))
        content.extend(self._worst_loss_groups(results))
        content.extend(self._selection_timeline_summary(results))
        content.extend(self._recommendations(results))

        self.report_file.write_text("\n".join(content), encoding="utf-8")

    def _executive_summary(self, results: list[AnalysisResult]) -> list[str]:
        total_groups = len(results)
        total_spins = sum(r.spins for r in results)
        total_signals = sum(r.prediction_signals for r in results)
        total_spin_attempts = sum(r.spin_attempts_evaluated for r in results)
        total_successes = sum(r.successful_predictions for r in results)
        total_misses = sum(r.missed_spin_attempts for r in results)

        success_rate = (
            total_successes / total_spin_attempts * 100
            if total_spin_attempts
            else 0
        )

        avg_spins_until_win = (
            total_spin_attempts / total_successes
            if total_successes
            else 0
        )

        avg_losses_before_win = (
            total_misses / total_successes
            if total_successes
            else 0
        )

        max_delay_result = max(
            results,
            key=lambda r: r.longest_losses_before_win,
            default=None,
        )

        lines = [
            "## Executive Summary",
            "",
            "| Metric | Value |",
            "|---|---:|",
            f"| Groups analysed | {total_groups:,} |",
            f"| Total spins analysed | {total_spins:,} |",
            f"| Selections generated | {total_signals:,} |",
            f"| Spin attempts evaluated while selection was active | {total_spin_attempts:,} |",
            f"| Wins | {total_successes:,} |",
            f"| Losses | {total_misses:,} |",
            f"| Win rate per evaluated spin | {success_rate:.2f}% |",
            f"| Average spins until win | {avg_spins_until_win:.2f} |",
            f"| Average losses before win | {avg_losses_before_win:.2f} |",
            "",
        ]

        if max_delay_result:
            lines.extend(
                [
                    f"**Longest losses before win:** `{max_delay_result.longest_losses_before_win}`",
                    "",
                    f"- Group: `{max_delay_result.group_name}`",
                    f"- Source: `{max_delay_result.source}`",
                    f"- Selection Group: `{max_delay_result.longest_delay_selection_group}`",
                    f"- Numbers: `{max_delay_result.longest_delay_numbers}`",
                    "",
                ]
            )

        return lines

    def _loss_distribution_summary(self, results: list[AnalysisResult]) -> list[str]:
        distribution = Counter()

        for result in results:
            distribution.update(result.losses_before_win_distribution)

        lines = [
            "## Losses Before Win Distribution",
            "",
        ]

        if not distribution:
            lines.append("No wins recorded.")
            lines.append("")
            return lines

        max_count = max(distribution.values())

        lines.extend(
            [
                "| Losses Before Win | Count | Visual |",
                "|---:|---:|---|",
            ]
        )

        for losses, count in sorted(distribution.items()):
            bar_size = int((count / max_count) * 30) if max_count else 0
            bar = "█" * max(1, bar_size)

            lines.append(
                f"| {losses} | {count} | `{bar}` |"
            )

        lines.append("")
        return lines

    def _group_summary(self, results: list[AnalysisResult]) -> list[str]:
        lines = [
            "## Group Summary",
            "",
            "| Group | Source | Spins | Selections | Attempts | Wins | Losses | Win Rate | Avg Losses Before Win | Longest Losses Before Win | Best Selection | Risky Selection |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|",
        ]

        for r in results:
            best = "NA"
            risky = "NA"

            if r.best_selection:
                b = r.best_selection
                best = (
                    f"{b.selection_group} `{b.selected_numbers}` "
                    f"Edge<=8={b.edge_within_8_vs_baseline:+.2f}%"
                )

            if r.risky_selection:
                rt = r.risky_selection
                risky = (
                    f"{rt.selection_group} `{rt.selected_numbers}` "
                    f"Edge<=8={rt.edge_within_8_vs_baseline:+.2f}%"
                )

            lines.append(
                f"| {r.group_name} | {r.source} | {r.spins:,} | "
                f"{r.prediction_signals:,} | {r.spin_attempts_evaluated:,} | "
                f"{r.successful_predictions:,} | {r.missed_spin_attempts:,} | "
                f"{r.prediction_success_rate:.2f}% | "
                f"{r.avg_losses_before_win:.2f} | "
                f"{r.longest_losses_before_win} | "
                f"{best} | {risky} |"
            )

        lines.append("")
        return lines

    def _worst_loss_groups(self, results: list[AnalysisResult]) -> list[str]:
        ranked = sorted(
            results,
            key=lambda r: r.longest_losses_before_win,
            reverse=True,
        )

        lines = [
            "## Groups With Highest Losses Before Win",
            "",
            "| Rank | Group | Source | Longest Losses Before Win | Avg Losses Before Win | Wins | Losses | Selection Numbers At Worst Point |",
            "|---:|---|---|---:|---:|---:|---:|---|",
        ]

        for rank, r in enumerate(ranked[:20], start=1):
            lines.append(
                f"| {rank} | {r.group_name} | {r.source} | "
                f"{r.longest_losses_before_win} | "
                f"{r.avg_losses_before_win:.2f} | "
                f"{r.successful_predictions} | "
                f"{r.missed_spin_attempts} | "
                f"`{r.longest_delay_numbers}` |"
            )

        lines.append("")
        return lines

    def _selection_timeline_summary(self, results: list[AnalysisResult]) -> list[str]:
        lines = [
            "## Selection Timeline",
            "",
            "This section shows each completed selection lifecycle: selection generated, losses recorded, then win.",
            "",
        ]

        for result in results:
            if not result.win_events:
                continue

            lines.extend(
                [
                    f"### {result.group_name}",
                    "",
                    "| # | Selection Group | Selected Numbers | Winning Number | Losses Before Win |",
                    "|---:|---|---|---:|---:|",
                ]
            )

            for index, event in enumerate(result.win_events, start=1):
                lines.append(
                    f"| {index} | {event.selection_group} | "
                    f"`{event.selected_numbers}` | "
                    f"{event.winning_number} | "
                    f"{event.losses_before_win} |"
                )

            lines.append("")

        return lines

    def _recommendations(self, results: list[AnalysisResult]) -> list[str]:
        all_selection_rows = self._collect_selection_rows(results)

        best = sorted(
            all_selection_rows,
            key=lambda r: (
                -r["edge_within_8"],
                r["longest_losses_before_win"],
                -r["wins"],
            ),
        )[:10]

        risky = sorted(
            all_selection_rows,
            key=lambda r: (
                r["edge_within_8"],
                -r["longest_losses_before_win"],
                -r["losses"],
            ),
        )[:10]

        lines = [
            "## Interpretation And Next Actions",
            "",
            "### Focus Candidates",
            "",
        ]

        if not best:
            lines.append("- No completed selections found.")
        else:
            for row in best:
                lines.append(
                    f"- `{row['selection_group']}` -> `{row['numbers']}`: "
                    f"wins `{row['wins']}`, losses `{row['losses']}`, "
                    f"average losses before win `{row['avg_losses_before_win']:.2f}`, "
                    f"longest losses before win `{row['longest_losses_before_win']}`, "
                    f"edge within 8 `{row['edge_within_8']:+.2f}%`."
                )

        lines.extend(["", "### Avoid / Treat Carefully", ""])

        if not risky:
            lines.append("- No risky selections found.")
        else:
            for row in risky:
                lines.append(
                    f"- `{row['selection_group']}` -> `{row['numbers']}`: "
                    f"wins `{row['wins']}`, losses `{row['losses']}`, "
                    f"average losses before win `{row['avg_losses_before_win']:.2f}`, "
                    f"longest losses before win `{row['longest_losses_before_win']}`, "
                    f"edge within 8 `{row['edge_within_8']:+.2f}%`."
                )

        lines.extend(
            [
                "",
                "### Important Notes",
                "",
                "- This report is generic selection-based reporting, not terminal-based reporting.",
                "- `Selections generated` means a new number set was created by the current strategy.",
                "- `Attempts` means spins checked while that selection was active.",
                "- `Losses before win` is the key metric: how many misses occurred before the selected numbers hit.",
                "- `Live analysis` and `Back-fill analysis` should be judged separately.",
                "- Very small groups should not be trusted independently.",
                "",
            ]
        )

        return lines

    def _collect_selection_rows(self, results: list[AnalysisResult]) -> list[dict]:
        rows = []

        for result in results:
            for selection_result in result.selection_results:
                rows.append(
                    {
                        "group_name": result.group_name,
                        "source": result.source,
                        "selection_group": selection_result.selection_group,
                        "numbers": selection_result.selected_numbers,
                        "attempts": selection_result.spin_attempts,
                        "wins": selection_result.successful_predictions,
                        "losses": selection_result.missed_spin_attempts,
                        "success_rate": selection_result.prediction_success_rate,
                        "avg_losses_before_win": selection_result.avg_losses_before_win,
                        "longest_losses_before_win": selection_result.longest_losses_before_win,
                        "edge_within_8": selection_result.edge_within_8_vs_baseline,
                    }
                )

        return rows

    @staticmethod
    def _confidence(groups_seen: int) -> str:
        if groups_seen >= 50:
            return "High"
        if groups_seen >= 20:
            return "Medium"
        if groups_seen >= 5:
            return "Low"
        return "Very Low"