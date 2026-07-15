"""Configuration loading for the roulette ML program."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class MLConfig:
    data_file: str
    source_format: str = "csv"
    latest_row_is_latest: bool = True
    top_row_is_latest: bool = True
    history_limit: int = 5000
    session_gap_minutes: int = 10
    candidate_windows: tuple[int, ...] = (10, 15, 25, 40)
    model_types: tuple[str, ...] = ("adaptive_recent", "naive_bayes", "markov_transition", "random_forest")
    auto_optimize: bool = False
    optimize_top_n: tuple[int, ...] = (5, 6, 8, 10, 12, 15, 18)
    optimizer_model_sets: tuple[tuple[str, ...], ...] = (("adaptive_recent",), ("markov_transition",), ("adaptive_recent", "markov_transition"))
    min_edge: float = 0.0
    require_positive_edge: bool = True
    validation_fraction: float = 0.25
    validation_limit: int = 2000
    smoothing: float = 0.7


def load_config(path: str | Path) -> MLConfig:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return config_from_dict(data)


def config_from_dict(data: dict[str, Any]) -> MLConfig:
    if "data_file" not in data:
        raise ValueError("ML config must include data_file.")
    source_format = str(data.get("source_format", "csv"))
    if source_format not in {"csv", "live_csv"}:
        raise ValueError("source_format must be 'csv' or 'live_csv'.")
    windows = tuple(int(value) for value in data.get("candidate_windows", (10, 15, 25, 40)))
    if not windows or any(window < 2 for window in windows):
        raise ValueError("candidate_windows must contain integers >= 2.")
    model_types = tuple(str(value) for value in data.get("model_types", ("adaptive_recent", "naive_bayes", "markov_transition", "random_forest")))
    allowed_models = {"adaptive_recent", "naive_bayes", "markov_transition", "random_forest"}
    if not model_types or any(model not in allowed_models for model in model_types):
        raise ValueError("model_types must contain one or more of: adaptive_recent, naive_bayes, markov_transition, random_forest.")
    optimize_top_n = tuple(int(value) for value in data.get("optimize_top_n", (5, 6, 8, 10, 12, 15, 18)))
    if not optimize_top_n or any(value < 1 or value > 37 for value in optimize_top_n):
        raise ValueError("optimize_top_n must contain integers from 1 to 37.")
    raw_model_sets = data.get("optimizer_model_sets", (("adaptive_recent",), ("markov_transition",), ("adaptive_recent", "markov_transition")))
    optimizer_model_sets = tuple(tuple(str(model) for model in model_set) for model_set in raw_model_sets)
    if not optimizer_model_sets or any(not model_set for model_set in optimizer_model_sets):
        raise ValueError("optimizer_model_sets must contain non-empty model type lists.")
    if any(model not in allowed_models for model_set in optimizer_model_sets for model in model_set):
        raise ValueError("optimizer_model_sets contains an unknown model type.")
    validation_fraction = float(data.get("validation_fraction", 0.25))
    if not 0.05 <= validation_fraction < 0.8:
        raise ValueError("validation_fraction must be between 0.05 and 0.8.")
    smoothing = float(data.get("smoothing", 0.7))
    if smoothing <= 0:
        raise ValueError("smoothing must be positive.")
    history_limit = int(data.get("history_limit", 5000))
    if history_limit < 0:
        raise ValueError("history_limit must be >= 0.")
    validation_limit = int(data.get("validation_limit", 2000))
    if validation_limit < 0:
        raise ValueError("validation_limit must be >= 0.")
    return MLConfig(
        data_file=str(data["data_file"]),
        source_format=source_format,
        latest_row_is_latest=bool(data.get("latest_row_is_latest", True)),
        top_row_is_latest=bool(data.get("top_row_is_latest", True)),
        history_limit=history_limit,
        session_gap_minutes=int(data.get("session_gap_minutes", 10)),
        candidate_windows=windows,
        model_types=model_types,
        auto_optimize=bool(data.get("auto_optimize", False)),
        optimize_top_n=optimize_top_n,
        optimizer_model_sets=optimizer_model_sets,
        min_edge=float(data.get("min_edge", 0.0)),
        require_positive_edge=bool(data.get("require_positive_edge", True)),
        validation_fraction=validation_fraction,
        validation_limit=validation_limit,
        smoothing=smoothing,
    )
