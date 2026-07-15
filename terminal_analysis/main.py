from pathlib import Path

from analysis_engine import TerminalAnalysisEngine
from loader import load_spin_groups
from logger_utils import setup_logger
from markdown_report_writer import MarkdownReportWriter
from report_generator import ReportGenerator
from report_paths import get_next_run_id
from terminal_analysis.selection_strategy import FunctionSelectionStrategy
from terminal_analysis.strategies.recent_two_sum_strategy import select_recent_two_sum
from terminal_analysis.strategy_utils import select_numbers_after_recent_outcome_v7

CSV_PATH = Path(
    "/Users/rahkumar32/Documents/00_RAHUL_KUMAR/TECH_PERS/DEV_MZN/data_analysis/data/lightning_roulette_live.csv"
)

MIN_GROUP_SIZE = 20


def is_back_fill_group(result_or_group) -> bool:
    return str(result_or_group.source).strip().lower() == "back_fill"


def main(recent_two_sum_select=None):
    run_id = get_next_run_id()
    logger = setup_logger(run_id)

    groups = load_spin_groups(CSV_PATH, logger)

    # engine = TerminalAnalysisEngine()
    # engine = TerminalAnalysisEngine(strategy=FunctionSelectionStrategy(name="TRANSITION_FEATURE_FILTER_V7",fn=select_numbers_after_recent_outcome_v7,))
    engine = TerminalAnalysisEngine(strategy=FunctionSelectionStrategy( name="RECENT_TWO_SUM", fn=select_recent_two_sum,))
    reporter = ReportGenerator(logger)

    all_results = []

    for group in groups:
        if len(group.rows) < MIN_GROUP_SIZE:
            logger.info(
                f"Skipping {group.group_name} because group size "
                f"{len(group.rows)} < MIN_GROUP_SIZE {MIN_GROUP_SIZE}"
            )
            continue

        result = engine.analyse_group(group)
        all_results.append(result)

        reporter.print_group_report(result)

    reporter.print_master_summary(all_results)

    back_fill_results = [
        result for result in all_results
        if is_back_fill_group(result)
    ]

    live_results = [
        result for result in all_results
        if not is_back_fill_group(result)
    ]

    live_report = MarkdownReportWriter(
        run_id=run_id,
        csv_path=CSV_PATH,
        report_type="live_analysis",
        title="Live / Non-Backfill Generic Selection Analysis Report",
    )

    back_fill_report = MarkdownReportWriter(
        run_id=run_id,
        csv_path=CSV_PATH,
        report_type="back_fill_analysis",
        title="Back-Fill Generic Selection Analysis Report",
    )

    live_report.write(live_results)
    back_fill_report.write(back_fill_results)

    logger.info(f"Live Markdown report created: {live_report.report_file.resolve()}")
    logger.info(
        f"Back-fill Markdown report created: "
        f"{back_fill_report.report_file.resolve()}"
    )


if __name__ == "__main__":
    main()