from collections import Counter
from pathlib import Path

import pandas as pd

from .models import SpinGroup

NUMBER_COLUMN = "number"
SOURCE_COLUMN = "source"
SETTLED_AT_COLUMN = "settled_at"


def normalize_source_name(source: str) -> str:
    return str(source).strip().lower().replace(" ", "_")


def load_spin_groups(csv_path: Path, logger) -> list[SpinGroup]:
    df = pd.read_csv(csv_path, dtype=str, low_memory=False)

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

    # IMPORTANT:
    # CSV top row is latest, bottom row is oldest.
    # Reverse once only. Do not sort by settled_at or source.
    df = df.iloc[::-1].reset_index(drop=True)

    logger.info(f"CSV path: {csv_path}")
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
            group_base_name = normalize_source_name(current_source)
            source_group_counter[group_base_name] += 1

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
        group_base_name = normalize_source_name(current_source)
        source_group_counter[group_base_name] += 1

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
    return groups