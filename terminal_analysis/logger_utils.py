import logging
import sys

from .report_paths import get_log_file


def setup_logger(run_id: str) -> logging.Logger:
    log_file = get_log_file(run_id)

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