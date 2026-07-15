from pathlib import Path

LOG_DIR = Path("logs")
REPORT_DIR = Path("reports")


def get_next_run_id() -> str:
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    existing = list(LOG_DIR.glob("recent_run_*.log"))
    max_run = 0

    for file in existing:
        try:
            run_no = int(file.stem.replace("recent_run_", ""))
            max_run = max(max_run, run_no)
        except ValueError:
            continue

    return f"recent_run_{max_run + 1}"


def get_log_file(run_id: str) -> Path:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    return LOG_DIR / f"{run_id}.log"


def get_markdown_report_file(run_id: str, report_type: str) -> Path:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    return REPORT_DIR / f"{run_id}_{report_type}.md"