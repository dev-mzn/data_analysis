"""Input parsing for pasted outcomes and CSV files."""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from .metadata import validate_number


@dataclass(frozen=True)
class OutcomeRecord:
    """A cleaned roulette CSV row in chronological engine order."""

    number: int
    settled_at: datetime | None = None
    raw_index: int | None = None
    session_id: int | None = None
    table_id: str | None = None
    source: str | None = None


def _parse_token(token: str) -> int | None:
    cleaned = token.strip()
    if cleaned == "" or cleaned.lower() in {"null", "none", "nan"}:
        return None
    try:
        value = int(cleaned)
    except ValueError as exc:
        raise ValueError(f"Invalid roulette outcome {token!r}; expected 0 to 36.") from exc
    return validate_number(value)


def parse_outcomes(raw: str, *, latest_row_is_latest: bool = True) -> list[int]:
    """Parse pasted CSV/text outcomes into oldest-to-newest integer outcomes."""
    if raw.strip() == "":
        return []
    sample = raw.lstrip()
    outcomes: list[int] = []
    if "\n" in raw or "number" in sample.splitlines()[0].lower():
        reader = csv.DictReader(io.StringIO(raw))
        if reader.fieldnames and "number" in [field.strip() for field in reader.fieldnames]:
            normalized = {field.strip(): field for field in reader.fieldnames}
            for row in reader:
                value = _parse_token(row.get(normalized["number"], ""))
                if value is not None:
                    outcomes.append(value)
        else:
            for row in csv.reader(io.StringIO(raw)):
                for token in row:
                    value = _parse_token(token)
                    if value is not None:
                        outcomes.append(value)
    else:
        for token in raw.replace("\n", ",").split(","):
            value = _parse_token(token)
            if value is not None:
                outcomes.append(value)
    if not latest_row_is_latest:
        outcomes.reverse()
    return outcomes


def parse_csv_file(path: str | Path, *, latest_row_is_latest: bool = True) -> list[int]:
    return parse_outcomes(Path(path).read_text(), latest_row_is_latest=latest_row_is_latest)


def parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    cleaned = value.strip()
    if not cleaned:
        return None
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(cleaned)
    except ValueError:
        return None


def row_has_done(row: dict[str, str]) -> bool:
    return any(str(value).strip().lower() == "done" for value in row.values())


def parse_live_csv_records(
    path: str | Path,
    *,
    top_row_is_latest: bool = True,
    session_gap_minutes: int = 10,
) -> list[OutcomeRecord]:
    """Parse the lightning roulette CSV.

    The source file stores the latest record at the top. The engine needs oldest to newest,
    so by default cleaned rows are reversed after `Done` rows are removed. Timestamps are
    used only to label sessions, never to sort the data.
    """
    with Path(path).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = [(idx, row) for idx, row in enumerate(reader) if not row_has_done(row)]

    if top_row_is_latest:
        rows = list(reversed(rows))

    records: list[OutcomeRecord] = []
    session_id = 0
    previous_ts: datetime | None = None
    for raw_index, row in rows:
        raw_number = (row.get("number") or "").strip()
        if raw_number == "":
            continue
        number = validate_number(int(raw_number))
        settled_at = parse_datetime(row.get("settled_at"))
        if previous_ts and settled_at:
            gap_seconds = abs((settled_at - previous_ts).total_seconds())
            if gap_seconds > session_gap_minutes * 60:
                session_id += 1
        records.append(
            OutcomeRecord(
                number=number,
                settled_at=settled_at,
                raw_index=raw_index,
                session_id=session_id,
                table_id=row.get("table_id"),
                source=row.get("source"),
            )
        )
        if settled_at:
            previous_ts = settled_at
    return records
