from __future__ import annotations

import csv
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable


# ============================================================
# CONFIGURATION
# ============================================================

BASE_RUNS_PATH = Path(
    "/Users/rahkumar32/Documents/00_RAHUL_KUMAR/TECH_PERS/DEV_MZN/"
    "event_plus/trading/artifacts/shadow/runs"
)

LEDGER_FILENAME = "trading_demo_ledger.csv"

OUTPUT_FOLDER = (
    Path(
        "/Users/rahkumar32/Documents/00_RAHUL_KUMAR/TECH_PERS/"
        "DEV_MZN/data_analysis/ledger_by_trigger"
    )
    / "_trigger_analysis_reports"
)

PREVIOUS_OUTCOME_COUNT = 3
NEXT_OUTCOME_COUNT = 15

OUTCOME_COLUMN_CANDIDATES = [
    "number",
    "outcome",
    "result",
    "winning_number",
    "roulette_number",
    "settled_number",
]

NA_VALUE = "NA"


# ============================================================
# DATA MODELS
# ============================================================

@dataclass(frozen=True)
class LedgerFile:
    date_folder: str
    runtime_folder: str
    runtime_number: int
    runtime_datetime: datetime | None
    path: Path


@dataclass(frozen=True)
class TriggerOccurrence:
    trigger: int
    date_folder: str
    runtime_folder: str
    ledger_path: str
    trigger_occurrence_in_ledger: int
    trigger_row_number: int
    trigger_outcome_index: int
    previous_outcomes: list[int | str]
    next_outcomes: list[int | str]


# ============================================================
# VALIDATION
# ============================================================

def resolve_triggers(
    configured_triggers: Iterable[int] | None,
) -> list[int]:
    """
    Return configured triggers.

    If None, an empty list or an empty tuple is supplied,
    analyse all triggers from 0 to 36.
    """
    if not configured_triggers:
        return list(range(37))

    triggers = sorted(set(configured_triggers))

    invalid = [
        number
        for number in triggers
        if number < 0 or number > 36
    ]

    if invalid:
        raise ValueError(
            f"Triggers must be between 0 and 36. "
            f"Invalid values: {invalid}"
        )

    return triggers


def validate_target_values(
    target_values: Iterable[int] | None,
) -> list[int]:
    """
    Return configured target values.

    If None, an empty list or an empty tuple is supplied,
    analyse all target outcomes from 0 to 36.
    """
    if not target_values:
        return list(range(37))

    values = sorted(set(target_values))

    invalid = [
        number
        for number in values
        if number < 0 or number > 36
    ]

    if invalid:
        raise ValueError(
            f"Target values must be between 0 and 36. "
            f"Invalid values: {invalid}"
        )

    return values


# ============================================================
# FOLDER AND LEDGER DISCOVERY
# ============================================================

def is_date_folder(folder: Path) -> bool:
    """
    Date folder format: YYYYMMDD
    """
    return (
        folder.is_dir()
        and bool(re.fullmatch(r"\d{8}", folder.name))
    )


def extract_runtime_details(
    runtime_folder_name: str,
) -> tuple[int, datetime | None]:
    """
    Parse a runtime folder such as:

    03_runtime_2026_07_12_01_39_08
    """
    pattern = re.compile(
        r"^(?P<run_number>\d+)_runtime_"
        r"(?P<year>\d{4})_"
        r"(?P<month>\d{2})_"
        r"(?P<day>\d{2})_"
        r"(?P<hour>\d{2})_"
        r"(?P<minute>\d{2})_"
        r"(?P<second>\d{2})$"
    )

    match = pattern.fullmatch(runtime_folder_name)

    if not match:
        return 999999, None

    runtime_number = int(match.group("run_number"))

    try:
        runtime_datetime = datetime(
            year=int(match.group("year")),
            month=int(match.group("month")),
            day=int(match.group("day")),
            hour=int(match.group("hour")),
            minute=int(match.group("minute")),
            second=int(match.group("second")),
        )
    except ValueError:
        runtime_datetime = None

    return runtime_number, runtime_datetime


def runtime_sort_key(runtime_folder: Path) -> tuple:
    """
    Sort runtime folders chronologically.
    """
    runtime_number, runtime_datetime = extract_runtime_details(
        runtime_folder.name
    )

    if runtime_datetime is not None:
        return (
            runtime_datetime,
            runtime_number,
            runtime_folder.name,
        )

    return (
        datetime.max,
        runtime_number,
        runtime_folder.name,
    )


def discover_ledger_files(
    base_path: Path,
) -> list[LedgerFile]:
    """
    Discover ledgers in chronological order.
    """
    if not base_path.exists():
        raise FileNotFoundError(
            f"Base runs folder does not exist:\n{base_path}"
        )

    date_folders = sorted(
        [
            folder
            for folder in base_path.iterdir()
            if is_date_folder(folder)
        ],
        key=lambda folder: folder.name,
    )

    ledger_files: list[LedgerFile] = []

    for date_folder in date_folders:
        runtime_folders = sorted(
            [
                folder
                for folder in date_folder.iterdir()
                if (
                    folder.is_dir()
                    and "_runtime_" in folder.name
                )
            ],
            key=runtime_sort_key,
        )

        for runtime_folder in runtime_folders:
            ledger_path = runtime_folder / LEDGER_FILENAME

            if not ledger_path.exists():
                print(
                    f"[SKIPPED] Ledger not found: "
                    f"{date_folder.name}/"
                    f"{runtime_folder.name}"
                )
                continue

            runtime_number, runtime_datetime = (
                extract_runtime_details(
                    runtime_folder.name
                )
            )

            ledger_files.append(
                LedgerFile(
                    date_folder=date_folder.name,
                    runtime_folder=runtime_folder.name,
                    runtime_number=runtime_number,
                    runtime_datetime=runtime_datetime,
                    path=ledger_path,
                )
            )

    return ledger_files


# ============================================================
# CSV READING
# ============================================================

def identify_outcome_column(
    fieldnames: list[str] | None,
) -> str:
    """
    Find the CSV column containing the outcome.
    """
    if not fieldnames:
        raise ValueError(
            "The CSV does not contain a header row."
        )

    normalised_columns = {
        column.strip().lower(): column
        for column in fieldnames
        if column
    }

    for candidate in OUTCOME_COLUMN_CANDIDATES:
        if candidate.lower() in normalised_columns:
            return normalised_columns[candidate.lower()]

    raise ValueError(
        "Could not identify the outcome column.\n"
        f"Available columns: {fieldnames}\n"
        f"Expected one of: "
        f"{OUTCOME_COLUMN_CANDIDATES}"
    )


def parse_outcome(
    raw_value: str | None,
) -> int | None:
    """
    Convert an outcome to an integer between 0 and 36.
    """
    if raw_value is None:
        return None

    value = str(raw_value).strip()

    if not value:
        return None

    try:
        number = int(float(value))
    except (TypeError, ValueError):
        return None

    if 0 <= number <= 36:
        return number

    return None


def read_ledger_outcomes(
    ledger: LedgerFile,
) -> tuple[list[int], str, int]:
    """
    Read one ledger from top to bottom.
    """
    outcomes: list[int] = []
    invalid_rows = 0

    with ledger.path.open(
        mode="r",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        reader = csv.DictReader(file)

        outcome_column = identify_outcome_column(
            reader.fieldnames
        )

        for row in reader:
            outcome = parse_outcome(
                row.get(outcome_column)
            )

            if outcome is None:
                invalid_rows += 1
                continue

            outcomes.append(outcome)

    return outcomes, outcome_column, invalid_rows


# ============================================================
# PREVIOUS AND FOLLOWING OUTCOMES
# ============================================================

def get_previous_outcomes(
    outcomes: list[int],
    trigger_index: int,
    count: int,
) -> list[int | str]:
    """
    Capture previous outcomes in chronological order.
    """
    start_index = trigger_index - count

    previous_values: list[int | str] = []

    for index in range(
        start_index,
        trigger_index,
    ):
        if index < 0:
            previous_values.append(NA_VALUE)
        else:
            previous_values.append(
                outcomes[index]
            )

    return previous_values


def get_next_outcomes(
    outcomes: list[int],
    trigger_index: int,
    count: int,
) -> list[int | str]:
    """
    Capture the next configured number of outcomes.
    """
    following_values: list[int | str] = []

    for offset in range(1, count + 1):
        following_index = (
            trigger_index + offset
        )

        if following_index >= len(outcomes):
            following_values.append(NA_VALUE)
        else:
            following_values.append(
                outcomes[following_index]
            )

    return following_values


def find_trigger_occurrences(
    ledger: LedgerFile,
    outcomes: list[int],
    trigger: int,
) -> list[TriggerOccurrence]:
    """
    Find all occurrences of one trigger in one ledger.
    """
    occurrences: list[TriggerOccurrence] = []
    occurrence_number = 0

    for trigger_index, outcome in enumerate(
        outcomes
    ):
        if outcome != trigger:
            continue

        occurrence_number += 1

        occurrences.append(
            TriggerOccurrence(
                trigger=trigger,
                date_folder=ledger.date_folder,
                runtime_folder=ledger.runtime_folder,
                ledger_path=str(ledger.path),
                trigger_occurrence_in_ledger=(
                    occurrence_number
                ),
                trigger_row_number=(
                    trigger_index + 2
                ),
                trigger_outcome_index=trigger_index,
                previous_outcomes=(
                    get_previous_outcomes(
                        outcomes=outcomes,
                        trigger_index=trigger_index,
                        count=PREVIOUS_OUTCOME_COUNT,
                    )
                ),
                next_outcomes=get_next_outcomes(
                    outcomes=outcomes,
                    trigger_index=trigger_index,
                    count=NEXT_OUTCOME_COUNT,
                ),
            )
        )

    return occurrences


# ============================================================
# CONSOLE OUTPUT
# ============================================================

def format_console_value(
    value: int | str,
) -> str:
    return f"{value:>2}"


def print_trigger_occurrence(
    occurrence: TriggerOccurrence,
) -> None:
    """
    Print immediate before and after values.
    """
    immediate_before = (
        occurrence.previous_outcomes[-1]
    )

    immediate_after = (
        occurrence.next_outcomes[0]
    )

    print(
        f"Trigger {occurrence.trigger:>2} | "
        f"Date {occurrence.date_folder} | "
        f"Run {occurrence.runtime_folder} | "
        f"Occurrence "
        f"#{occurrence.trigger_occurrence_in_ledger}"
    )

    print(
        "    "
        f"Before: "
        f"{format_console_value(immediate_before)}"
        f"  ->  Trigger: "
        f"{occurrence.trigger:>2}"
        f"  ->  After: "
        f"{format_console_value(immediate_after)}"
    )


# ============================================================
# TARGET DELAY ANALYSIS
# ============================================================

def find_first_target_distance(
    outcomes: list[int],
    trigger_index: int,
    target: int,
) -> tuple[int | str, int | str]:
    """
    Find the first target occurrence after the trigger.
    """
    for following_index in range(
        trigger_index + 1,
        len(outcomes),
    ):
        if outcomes[following_index] == target:
            return (
                following_index - trigger_index,
                following_index,
            )

    return NA_VALUE, NA_VALUE


def create_target_delay_rows(
    ledger: LedgerFile,
    outcomes: list[int],
    occurrence: TriggerOccurrence,
    target_values: list[int],
) -> list[dict]:
    """
    Create one row for every target value.
    """
    rows: list[dict] = []

    for target in target_values:
        distance, found_index = (
            find_first_target_distance(
                outcomes=outcomes,
                trigger_index=(
                    occurrence.trigger_outcome_index
                ),
                target=target,
            )
        )

        found = distance != NA_VALUE

        rows.append(
            {
                "trigger": occurrence.trigger,
                "target_value": target,
                "date_folder":
                    ledger.date_folder,
                "runtime_folder":
                    ledger.runtime_folder,
                "trigger_occurrence_in_ledger":
                    occurrence
                    .trigger_occurrence_in_ledger,
                "trigger_outcome_position":
                    occurrence
                    .trigger_outcome_index
                    + 1,
                "target_found_after_trigger":
                    "YES" if found else "NO",
                "outcomes_until_first_target":
                    distance,
                "target_outcome_position":
                    (
                        found_index + 1
                        if found
                        else NA_VALUE
                    ),
                "remaining_outcomes_after_trigger":
                    (
                        len(outcomes)
                        - occurrence
                        .trigger_outcome_index
                        - 1
                    ),
                "ledger_total_outcomes":
                    len(outcomes),
                "ledger_path":
                    str(ledger.path),
            }
        )

    return rows


# ============================================================
# LEDGER FREQUENCY ANALYSIS
# ============================================================

def count_numbers_after_trigger(
    occurrences: list[TriggerOccurrence],
) -> Counter:
    """
    Count outcomes appearing in next-outcome windows.
    """
    number_counts: Counter = Counter()

    for occurrence in occurrences:
        for value in occurrence.next_outcomes:
            if isinstance(value, int):
                number_counts[value] += 1

    return number_counts


def count_numbers_by_following_position(
    occurrences: list[TriggerOccurrence],
) -> dict[int, Counter]:
    """
    Count numbers by position after the trigger.
    """
    position_counts: dict[int, Counter] = {
        position: Counter()
        for position in range(
            1,
            NEXT_OUTCOME_COUNT + 1,
        )
    }

    for occurrence in occurrences:
        for position, value in enumerate(
            occurrence.next_outcomes,
            start=1,
        ):
            if isinstance(value, int):
                position_counts[position][
                    value
                ] += 1

    return position_counts


def create_ledger_frequency_rows(
    ledger: LedgerFile,
    trigger: int,
    occurrences: list[TriggerOccurrence],
) -> list[dict]:
    """
    Create 37 frequency rows for one ledger.
    """
    number_counts = (
        count_numbers_after_trigger(
            occurrences
        )
    )

    position_counts = (
        count_numbers_by_following_position(
            occurrences
        )
    )

    total_valid_following_outcomes = sum(
        number_counts.values()
    )

    rows: list[dict] = []

    for number in range(37):
        total_appeared = (
            number_counts[number]
        )

        percentage = (
            round(
                (
                    total_appeared
                    / total_valid_following_outcomes
                    * 100
                ),
                4,
            )
            if total_valid_following_outcomes
            else 0.0
        )

        row = {
            "trigger": trigger,
            "date_folder":
                ledger.date_folder,
            "runtime_folder":
                ledger.runtime_folder,
            "number": number,
            "trigger_occurrences_in_ledger":
                len(occurrences),
            "following_window_size":
                NEXT_OUTCOME_COUNT,
            "total_valid_following_outcomes":
                total_valid_following_outcomes,
            "number_appeared_count":
                total_appeared,
            "appearance_percentage":
                percentage,
        }

        for position in range(
            1,
            NEXT_OUTCOME_COUNT + 1,
        ):
            row[
                f"appeared_at_after_position_"
                f"{position}"
            ] = (
                position_counts[position][number]
            )

        row["ledger_path"] = str(
            ledger.path
        )

        rows.append(row)

    return rows


def create_ledger_ranking_rows(
    ledger: LedgerFile,
    trigger: int,
    occurrences: list[TriggerOccurrence],
) -> list[dict]:
    """
    Rank 0-36 for one ledger.
    """
    number_counts = (
        count_numbers_after_trigger(
            occurrences
        )
    )

    ranking = sorted(
        range(37),
        key=lambda number: (
            -number_counts[number],
            number,
        ),
    )

    rows: list[dict] = []

    for rank, number in enumerate(
        ranking,
        start=1,
    ):
        rows.append(
            {
                "trigger": trigger,
                "date_folder":
                    ledger.date_folder,
                "runtime_folder":
                    ledger.runtime_folder,
                "rank": rank,
                "number": number,
                "appeared_count":
                    number_counts[number],
                "trigger_occurrences_in_ledger":
                    len(occurrences),
                "ledger_path":
                    str(ledger.path),
            }
        )

    return rows


# ============================================================
# OCCURRENCE CSV ROW
# ============================================================

def create_occurrence_report_row(
    occurrence: TriggerOccurrence,
) -> dict:
    """
    Convert one occurrence to one flat CSV row.
    """
    row = {
        "trigger":
            occurrence.trigger,
        "date_folder":
            occurrence.date_folder,
        "runtime_folder":
            occurrence.runtime_folder,
        "trigger_occurrence_in_ledger":
            occurrence
            .trigger_occurrence_in_ledger,
        "trigger_csv_row_number":
            occurrence.trigger_row_number,
        "trigger_outcome_position":
            occurrence
            .trigger_outcome_index
            + 1,
    }

    for position, value in enumerate(
        occurrence.previous_outcomes,
        start=1,
    ):
        column_name = (
            f"previous_"
            f"{PREVIOUS_OUTCOME_COUNT - position + 1}"
        )

        row[column_name] = value

    row["trigger_value"] = (
        occurrence.trigger
    )

    for position, value in enumerate(
        occurrence.next_outcomes,
        start=1,
    ):
        row[f"next_{position}"] = value

    row["immediate_before"] = (
        occurrence.previous_outcomes[-1]
    )

    row["immediate_after"] = (
        occurrence.next_outcomes[0]
    )

    row["ledger_path"] = (
        occurrence.ledger_path
    )

    return row


# ============================================================
# MARKDOWN OCCURRENCE REPORT
# ============================================================

def normalise_sequence_value(
    value: int | str | None,
) -> int:
    """
    Convert sequence values to sortable integers.
    """
    if value is None:
        return 99

    if isinstance(value, int):
        return value

    text = str(value).strip()

    if (
        not text
        or text.upper() == NA_VALUE
    ):
        return 99

    try:
        return int(float(text))
    except (TypeError, ValueError):
        return 99


def format_markdown_sequence_value(
    value: int | str | None,
) -> str:
    """
    Format a sequence value.
    """
    if value is None:
        return NA_VALUE

    text = str(value).strip()

    if (
        not text
        or text.upper() == NA_VALUE
    ):
        return NA_VALUE

    return text


def trim_trailing_na(
    values: list[int | str],
) -> list[int | str]:
    """
    Remove trailing NA values.
    """
    trimmed = list(values)

    while (
        trimmed
        and str(trimmed[-1]).upper()
        == NA_VALUE
    ):
        trimmed.pop()

    return trimmed


def build_occurrence_sequence(
    occurrence: TriggerOccurrence,
) -> str:
    """
    Build:

    19 → 15 → 30 → [13] → 13 → 27
    """
    previous_values = [
        format_markdown_sequence_value(value)
        for value
        in occurrence.previous_outcomes
    ]

    following_values = [
        format_markdown_sequence_value(value)
        for value
        in trim_trailing_na(
            occurrence.next_outcomes
        )
    ]

    sequence_parts = [
        *previous_values,
        f"[{occurrence.trigger}]",
        *following_values,
    ]

    return " → ".join(sequence_parts)


def occurrence_sequence_sort_key(
    occurrence: TriggerOccurrence,
) -> tuple:
    """
    Sort similar sequences together.
    """
    previous_key = tuple(
        normalise_sequence_value(value)
        for value
        in occurrence.previous_outcomes
    )

    following_key = tuple(
        normalise_sequence_value(value)
        for value
        in occurrence.next_outcomes
    )

    return previous_key + following_key


def group_occurrence_sequences(
    occurrences: list[TriggerOccurrence],
) -> list[dict]:
    """
    Group identical readable sequences.
    """
    grouped: dict[str, dict] = {}

    for occurrence in occurrences:
        sequence = build_occurrence_sequence(
            occurrence
        )

        if sequence not in grouped:
            grouped[sequence] = {
                "sequence": sequence,
                "count": 0,
                "example": occurrence,
                "occurrences": [],
            }

        grouped[sequence]["count"] += 1

        grouped[sequence][
            "occurrences"
        ].append(occurrence)

    return sorted(
        grouped.values(),
        key=lambda group: (
            occurrence_sequence_sort_key(
                group["example"]
            ),
            -group["count"],
        ),
    )


def write_occurrences_markdown_report(
    output_path: Path,
    trigger: int,
    occurrences: list[TriggerOccurrence],
) -> None:
    """
    Write a grouped Markdown report.
    """
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    sorted_groups = (
        group_occurrence_sequences(
            occurrences
        )
    )

    total_occurrences = len(
        occurrences
    )

    unique_sequences = len(
        sorted_groups
    )

    repeated_occurrences = (
        total_occurrences
        - unique_sequences
    )

    with output_path.open(
        mode="w",
        encoding="utf-8",
    ) as file:
        file.write(
            f"# Trigger {trigger} "
            f"Occurrence Sequences\n\n"
        )

        file.write("## Summary\n\n")

        file.write(
            f"- **Trigger:** `{trigger}`\n"
        )

        file.write(
            f"- **Total occurrences:** "
            f"`{total_occurrences}`\n"
        )

        file.write(
            f"- **Unique sequences:** "
            f"`{unique_sequences}`\n"
        )

        file.write(
            f"- **Repeated occurrences:** "
            f"`{repeated_occurrences}`\n"
        )

        file.write(
            f"- **Previous outcomes captured:** "
            f"`{PREVIOUS_OUTCOME_COUNT}`\n"
        )

        file.write(
            f"- **Following outcomes captured:** "
            f"`{NEXT_OUTCOME_COUNT}`\n\n"
        )

        file.write(
            "> Trigger is displayed inside square "
            "brackets. Identical sequences are "
            "grouped together.\n\n"
        )

        file.write(
            "## Grouped Readable Sequences\n\n"
        )

        if not sorted_groups:
            file.write(
                f"No occurrences of trigger "
                f"`{trigger}` were found.\n\n"
            )
        else:
            for sequence_number, group in enumerate(
                sorted_groups,
                start=1,
            ):
                count = group["count"]

                repeat_text = (
                    "1 occurrence"
                    if count == 1
                    else f"{count} occurrences"
                )

                file.write(
                    f"### {sequence_number}. "
                    f"{repeat_text}\n\n"
                )

                file.write(
                    f"`{group['sequence']}`\n\n"
                )

        file.write("---\n\n")

        file.write(
            "## Sequence Frequency Table\n\n"
        )

        file.write(
            "| Sequence | Count | Percentage |\n"
            "|---|---:|---:|\n"
        )

        for group in sorted_groups:
            count = group["count"]

            percentage = (
                count
                / total_occurrences
                * 100
                if total_occurrences
                else 0.0
            )

            file.write(
                f"| `{group['sequence']}` "
                f"| {count} "
                f"| {percentage:.2f}% |\n"
            )

        file.write("\n---\n\n")

        file.write(
            "## Detailed Ledger References\n\n"
        )

        for sequence_number, group in enumerate(
            sorted_groups,
            start=1,
        ):
            count = group["count"]

            file.write(
                f"### Sequence "
                f"{sequence_number} — "
                f"{count} occurrence"
            )

            if count != 1:
                file.write("s")

            file.write("\n\n")

            file.write(
                f"`{group['sequence']}`\n\n"
            )

            file.write(
                "| Date | Runtime | "
                "Occurrence in ledger | "
                "Trigger position | "
                "Before | After |\n"
            )

            file.write(
                "|---|---|---:|---:|---:|---:|\n"
            )

            sorted_occurrences = sorted(
                group["occurrences"],
                key=lambda item: (
                    item.date_folder,
                    item.runtime_folder,
                    item.trigger_outcome_index,
                ),
            )

            for occurrence in sorted_occurrences:
                immediate_before = (
                    occurrence
                    .previous_outcomes[-1]
                    if occurrence
                    .previous_outcomes
                    else NA_VALUE
                )

                immediate_after = (
                    occurrence
                    .next_outcomes[0]
                    if occurrence
                    .next_outcomes
                    else NA_VALUE
                )

                file.write(
                    f"| {occurrence.date_folder} "
                    f"| `{occurrence.runtime_folder}` "
                    f"| "
                    f"{occurrence.trigger_occurrence_in_ledger} "
                    f"| "
                    f"{occurrence.trigger_outcome_index + 1} "
                    f"| {immediate_before} "
                    f"| {immediate_after} |\n"
                )

            file.write("\n")

    print(
        f"[MARKDOWN REPORT] {output_path}"
    )


# ============================================================
# CSV WRITING
# ============================================================

def write_csv_report(
    output_path: Path,
    rows: list[dict],
    fieldnames: list[str] | None = None,
) -> None:
    """
    Write rows to CSV.
    """
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    if not rows and not fieldnames:
        print(
            f"[NO DATA] Report not written: "
            f"{output_path.name}"
        )
        return

    if fieldnames is None:
        fieldnames = list(
            rows[0].keys()
        )

    with output_path.open(
        mode="w",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            extrasaction="ignore",
        )

        writer.writeheader()

        if rows:
            writer.writerows(rows)

    print(f"[REPORT] {output_path}")


def occurrence_report_fieldnames(
) -> list[str]:
    fields = [
        "trigger",
        "date_folder",
        "runtime_folder",
        "trigger_occurrence_in_ledger",
        "trigger_csv_row_number",
        "trigger_outcome_position",
    ]

    fields.extend(
        [
            f"previous_{position}"
            for position in range(
                PREVIOUS_OUTCOME_COUNT,
                0,
                -1,
            )
        ]
    )

    fields.append("trigger_value")

    fields.extend(
        [
            f"next_{position}"
            for position in range(
                1,
                NEXT_OUTCOME_COUNT + 1,
            )
        ]
    )

    fields.extend(
        [
            "immediate_before",
            "immediate_after",
            "ledger_path",
        ]
    )

    return fields


def frequency_report_fieldnames(
) -> list[str]:
    fields = [
        "trigger",
        "date_folder",
        "runtime_folder",
        "number",
        "trigger_occurrences_in_ledger",
        "following_window_size",
        "total_valid_following_outcomes",
        "number_appeared_count",
        "appearance_percentage",
    ]

    fields.extend(
        [
            f"appeared_at_after_position_"
            f"{position}"
            for position in range(
                1,
                NEXT_OUTCOME_COUNT + 1,
            )
        ]
    )

    fields.append("ledger_path")

    return fields


# ============================================================
# PER-TRIGGER ANALYSIS
# ============================================================

def analyse_trigger(
    trigger: int,
    ledger_data: list[
        tuple[LedgerFile, list[int]]
    ],
    target_values: list[int],
    output_folder: Path,
) -> dict:
    """
    Analyse one trigger across every ledger.
    """
    occurrence_rows: list[dict] = []
    target_delay_rows: list[dict] = []
    frequency_rows: list[dict] = []
    ranking_rows: list[dict] = []

    all_trigger_occurrences: list[
        TriggerOccurrence
    ] = []

    ledgers_with_trigger = 0
    total_occurrences = 0

    print()
    print("=" * 100)
    print(
        f"ANALYSING TRIGGER: {trigger}"
    )
    print("=" * 100)

    for ledger, outcomes in ledger_data:
        occurrences = (
            find_trigger_occurrences(
                ledger=ledger,
                outcomes=outcomes,
                trigger=trigger,
            )
        )

        all_trigger_occurrences.extend(
            occurrences
        )

        if occurrences:
            ledgers_with_trigger += 1
            total_occurrences += len(
                occurrences
            )

            print()
            print(
                f"Ledger: "
                f"{ledger.date_folder}/"
                f"{ledger.runtime_folder}"
            )

            print(
                f"Total outcomes: "
                f"{len(outcomes)} | "
                f"Trigger {trigger} occurrences: "
                f"{len(occurrences)}"
            )

            print("-" * 100)

            for occurrence in occurrences:
                print_trigger_occurrence(
                    occurrence
                )

                occurrence_rows.append(
                    create_occurrence_report_row(
                        occurrence
                    )
                )

                target_delay_rows.extend(
                    create_target_delay_rows(
                        ledger=ledger,
                        outcomes=outcomes,
                        occurrence=occurrence,
                        target_values=target_values,
                    )
                )

        frequency_rows.extend(
            create_ledger_frequency_rows(
                ledger=ledger,
                trigger=trigger,
                occurrences=occurrences,
            )
        )

        ranking_rows.extend(
            create_ledger_ranking_rows(
                ledger=ledger,
                trigger=trigger,
                occurrences=occurrences,
            )
        )

    trigger_identifier = (
        f"{trigger:02d}"
    )

    write_csv_report(
        output_path=(
            output_folder
            / (
                f"trigger_{trigger_identifier}"
                f"_occurrences.csv"
            )
        ),
        rows=occurrence_rows,
        fieldnames=(
            occurrence_report_fieldnames()
        ),
    )

    write_occurrences_markdown_report(
        output_path=(
            output_folder
            / (
                f"trigger_{trigger_identifier}"
                f"_occurrences.md"
            )
        ),
        trigger=trigger,
        occurrences=(
            all_trigger_occurrences
        ),
    )

    write_csv_report(
        output_path=(
            output_folder
            / (
                f"trigger_{trigger_identifier}"
                f"_target_delays.csv"
            )
        ),
        rows=target_delay_rows,
        fieldnames=[
            "trigger",
            "target_value",
            "date_folder",
            "runtime_folder",
            "trigger_occurrence_in_ledger",
            "trigger_outcome_position",
            "target_found_after_trigger",
            "outcomes_until_first_target",
            "target_outcome_position",
            "remaining_outcomes_after_trigger",
            "ledger_total_outcomes",
            "ledger_path",
        ],
    )

    write_csv_report(
        output_path=(
            output_folder
            / (
                f"trigger_{trigger_identifier}"
                f"_ledger_frequency.csv"
            )
        ),
        rows=frequency_rows,
        fieldnames=(
            frequency_report_fieldnames()
        ),
    )

    write_csv_report(
        output_path=(
            output_folder
            / (
                f"trigger_{trigger_identifier}"
                f"_ledger_ranking.csv"
            )
        ),
        rows=ranking_rows,
        fieldnames=[
            "trigger",
            "date_folder",
            "runtime_folder",
            "rank",
            "number",
            "appeared_count",
            "trigger_occurrences_in_ledger",
            "ledger_path",
        ],
    )

    return {
        "trigger": trigger,
        "total_ledgers_checked":
            len(ledger_data),
        "ledgers_with_trigger":
            ledgers_with_trigger,
        "total_trigger_occurrences":
            total_occurrences,
    }


# ============================================================
# LOAD ALL LEDGERS
# ============================================================

def load_all_ledgers(
    ledger_files: list[LedgerFile],
) -> tuple[
    list[tuple[LedgerFile, list[int]]],
    list[dict],
]:
    """
    Read every ledger once.
    """
    ledger_data: list[
        tuple[LedgerFile, list[int]]
    ] = []

    audit_rows: list[dict] = []

    for ledger_number, ledger in enumerate(
        ledger_files,
        start=1,
    ):
        try:
            (
                outcomes,
                outcome_column,
                invalid_rows,
            ) = read_ledger_outcomes(ledger)

            ledger_data.append(
                (ledger, outcomes)
            )

            audit_rows.append(
                {
                    "ledger_sequence":
                        ledger_number,
                    "date_folder":
                        ledger.date_folder,
                    "runtime_folder":
                        ledger.runtime_folder,
                    "runtime_number":
                        ledger.runtime_number,
                    "runtime_datetime":
                        (
                            ledger.runtime_datetime
                            .isoformat(sep=" ")
                            if ledger
                            .runtime_datetime
                            else NA_VALUE
                        ),
                    "outcome_column":
                        outcome_column,
                    "valid_outcomes":
                        len(outcomes),
                    "invalid_or_skipped_rows":
                        invalid_rows,
                    "status": "READ",
                    "error": "",
                    "ledger_path":
                        str(ledger.path),
                }
            )

            print(
                f"[READ "
                f"{ledger_number:>4}/"
                f"{len(ledger_files)}] "
                f"{ledger.date_folder}/"
                f"{ledger.runtime_folder} | "
                f"Outcomes: {len(outcomes)}"
            )

        except Exception as error:
            audit_rows.append(
                {
                    "ledger_sequence":
                        ledger_number,
                    "date_folder":
                        ledger.date_folder,
                    "runtime_folder":
                        ledger.runtime_folder,
                    "runtime_number":
                        ledger.runtime_number,
                    "runtime_datetime":
                        (
                            ledger.runtime_datetime
                            .isoformat(sep=" ")
                            if ledger
                            .runtime_datetime
                            else NA_VALUE
                        ),
                    "outcome_column":
                        NA_VALUE,
                    "valid_outcomes": 0,
                    "invalid_or_skipped_rows":
                        0,
                    "status": "ERROR",
                    "error": str(error),
                    "ledger_path":
                        str(ledger.path),
                }
            )

            print(
                f"[ERROR] Could not read "
                f"{ledger.path}\n"
                f"        {error}"
            )

    return ledger_data, audit_rows


# ============================================================
# MAIN
# ============================================================

def main(
    configured_triggers: (
        Iterable[int] | None
    ) = None,
    configured_target_values: (
        Iterable[int] | None
    ) = None,
) -> None:
    """
    Run the complete analysis.

    main()
        Analyses triggers 0-36.
        Analyses target outcomes 0-36.

    main(
        configured_triggers=[13, 15],
        configured_target_values=[22],
    )
        Analyses only triggers 13 and 15
        against target 22.
    """
    triggers = resolve_triggers(
        configured_triggers
    )

    target_values = (
        validate_target_values(
            configured_target_values
        )
    )

    OUTPUT_FOLDER.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("=" * 100)
    print(
        "ROULETTE LEDGER TRIGGER ANALYSIS"
    )
    print("=" * 100)

    print(
        f"Runs folder          : "
        f"{BASE_RUNS_PATH}"
    )

    print(
        f"Output folder        : "
        f"{OUTPUT_FOLDER}"
    )

    print(
        f"Triggers             : "
        f"{triggers}"
    )

    print(
        f"Target values        : "
        f"{target_values}"
    )

    print(
        f"Previous outcomes    : "
        f"{PREVIOUS_OUTCOME_COUNT}"
    )

    print(
        f"Following outcomes   : "
        f"{NEXT_OUTCOME_COUNT}"
    )

    print("=" * 100)

    ledger_files = discover_ledger_files(
        BASE_RUNS_PATH
    )

    if not ledger_files:
        print(
            "No trading_demo_ledger.csv "
            "files were found."
        )
        return

    print(
        f"\nDiscovered "
        f"{len(ledger_files)} "
        f"ledger files.\n"
    )

    ledger_data, audit_rows = (
        load_all_ledgers(
            ledger_files
        )
    )

    write_csv_report(
        output_path=(
            OUTPUT_FOLDER
            / "ledger_read_audit.csv"
        ),
        rows=audit_rows,
    )

    if not ledger_data:
        print(
            "No valid ledgers could be loaded."
        )
        return

    summary_rows: list[dict] = []

    for trigger_number, trigger in enumerate(
        triggers,
        start=1,
    ):
        print()
        print(
            f"Processing trigger "
            f"{trigger} "
            f"({trigger_number}/"
            f"{len(triggers)})"
        )

        summary = analyse_trigger(
            trigger=trigger,
            ledger_data=ledger_data,
            target_values=target_values,
            output_folder=OUTPUT_FOLDER,
        )

        summary_rows.append(summary)

    write_csv_report(
        output_path=(
            OUTPUT_FOLDER
            / "trigger_analysis_summary.csv"
        ),
        rows=summary_rows,
        fieldnames=[
            "trigger",
            "total_ledgers_checked",
            "ledgers_with_trigger",
            "total_trigger_occurrences",
        ],
    )

    print()
    print("=" * 100)
    print("ANALYSIS COMPLETED")
    print("=" * 100)

    print(
        f"Ledgers discovered : "
        f"{len(ledger_files)}"
    )

    print(
        f"Ledgers processed  : "
        f"{len(ledger_data)}"
    )

    print(
        f"Triggers analysed  : "
        f"{len(triggers)}"
    )

    print(
        f"Targets analysed   : "
        f"{len(target_values)}"
    )

    print(
        f"Reports folder     : "
        f"{OUTPUT_FOLDER}"
    )

    print("=" * 100)


if __name__ == "__main__":
    # Running main() with no values means:
    #
    # Triggers: 0 to 36
    # Targets:  0 to 36
    #
    main()

    # To analyse selected values only,
    # replace main() above with:
    #
    # main(
    #     configured_triggers=[13, 15],
    #     configured_target_values=[22],
    # )