"""Prediction response assembly and live-session state for the API app."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from roulette_engine.engine import RouletteEngine
from roulette_engine.input import parse_outcomes
from roulette_engine.metadata import SAFETY_NOTE, validate_number

DEFAULT_MIN_HISTORY = 5
DEFAULT_SESSION_ID = "default"


def _as_outcomes(payload: dict[str, Any]) -> list[int]:
    raw_outcomes = payload.get("recent_outcomes", payload.get("outcomes"))
    latest_row_is_latest = bool(payload.get("latest_row_is_latest", True))
    if raw_outcomes is None:
        raise ValueError("Request must include recent_outcomes as a list, CSV text, or comma-separated text.")
    if isinstance(raw_outcomes, str):
        outcomes = parse_outcomes(raw_outcomes, latest_row_is_latest=latest_row_is_latest)
    elif isinstance(raw_outcomes, list):
        text = ",".join(str(value) for value in raw_outcomes)
        outcomes = parse_outcomes(text, latest_row_is_latest=latest_row_is_latest)
    else:
        raise ValueError("recent_outcomes must be a list of numbers or text.")
    if len(outcomes) < int(payload.get("minimum_history", DEFAULT_MIN_HISTORY)):
        raise ValueError(f"At least {payload.get('minimum_history', DEFAULT_MIN_HISTORY)} recent outcomes are required.")
    return outcomes


def _parse_number_sequence(raw_outcomes: Any, *, field_name: str, latest_row_is_latest: bool = True) -> list[int]:
    if raw_outcomes is None:
        return []
    if isinstance(raw_outcomes, str):
        return parse_outcomes(raw_outcomes, latest_row_is_latest=latest_row_is_latest)
    if isinstance(raw_outcomes, list):
        text = ",".join(str(value) for value in raw_outcomes)
        return parse_outcomes(text, latest_row_is_latest=latest_row_is_latest)
    raise ValueError(f"{field_name} must be a list of numbers or text.")


def _confidence_label(score: float) -> str:
    if score >= 0.70:
        return "elevated"
    if score >= 0.45:
        return "moderate"
    return "low"


def _latest_state_snapshot(report: dict[str, Any]) -> dict[str, Any]:
    state = report.get("current_state_pressure_analysis", {})
    pressure = report.get("current_factor_pressure_dashboard", {})
    return {
        "latest_outcome_summary": report.get("latest_outcome_summary", {}),
        "state_windows_available": sorted(state.keys(), key=lambda value: (value != "all", str(value))),
        "factor_windows_available": sorted(pressure.keys(), key=lambda value: (value != "all", str(value))),
        "active_pattern_count": len(report.get("current_active_pattern_dashboard", [])),
        "similar_state_match_count": len(report.get("similar_historical_states", [])),
        "continuation_correction_signals": report.get("current_continuation_correction_analysis", {}),
    }


def build_prediction_response(payload: dict[str, Any], *, engine: RouletteEngine | None = None) -> dict[str, Any]:
    """Build a JSON-ready response ranking the next five candidate numbers.

    The output is intentionally phrased as candidate ranking from historical-state
    evidence, not deterministic next-number prediction.
    """
    outcomes = _as_outcomes(payload)
    active_engine = engine or RouletteEngine()
    prediction = active_engine.predict(outcomes)
    report = active_engine.report(outcomes)
    top_n = int(payload.get("top_n", 5))
    if top_n < 1 or top_n > 37:
        raise ValueError("top_n must be between 1 and 37.")
    candidates = []
    for rank, detail in enumerate(prediction.top(top_n), start=1):
        candidates.append(
            {
                "rank": rank,
                "number": detail.number,
                "score": detail.final_score,
                "confidence": _confidence_label(detail.final_score),
                "component_scores": detail.components,
                "why_selected": detail.supports or ["ranked by combined normalized evidence layers"],
                "warnings": detail.warnings,
            }
        )
    return {
        "app": "roulette-historical-state-api",
        "mode": "historical_state_candidate_ranking",
        "safety_note": SAFETY_NOTE,
        "input_summary": {
            "outcome_count": len(outcomes),
            "latest_number": outcomes[-1],
            "oldest_first_newest_last": True,
        },
        "top_5_possible_numbers": [item["number"] for item in candidates[:5]],
        "candidates": candidates,
        "state_features_for_ml_stage": _latest_state_snapshot(report),
        "ml_stage_ready": {
            "random_forest": True,
            "xgboost": True,
            "lightgbm": True,
            "note": "Use the state features and ranked evidence as supervised-learning inputs; do not train on future outcomes inside a prediction request.",
        },
    }


@dataclass
class LivePredictionSession:
    """Stateful live loop: historical base + live outcomes + previous candidate set."""

    historical_records: list[int]
    live_outcomes: list[int]
    top_n: int = 5
    engine: RouletteEngine = field(default_factory=RouletteEngine)
    previous_candidates: list[int] = field(default_factory=list)
    settled_results: list[dict[str, Any]] = field(default_factory=list)

    def start_response(self) -> dict[str, Any]:
        prediction = self._next_prediction()
        self.previous_candidates = prediction["top_5_possible_numbers"]
        return {
            "mode": "live_session_started",
            "safety_note": SAFETY_NOTE,
            "history_summary": self._history_summary(),
            "result_for_new_spin": None,
            "next_top_5_possible_numbers": self.previous_candidates,
            "prediction": prediction,
        }

    def record_spin(self, number: int) -> dict[str, Any]:
        actual = validate_number(number)
        if not self.previous_candidates:
            raise ValueError("Session has no active prediction. Start the session before recording a spin.")
        result = {
            "actual_number": actual,
            "previous_top_5_possible_numbers": list(self.previous_candidates),
            "won": actual in self.previous_candidates,
            "outcome": "win" if actual in self.previous_candidates else "loss",
        }
        self.live_outcomes.append(actual)
        self.settled_results.append(result)
        prediction = self._next_prediction()
        self.previous_candidates = prediction["top_5_possible_numbers"]
        return {
            "mode": "live_spin_recorded",
            "safety_note": SAFETY_NOTE,
            "history_summary": self._history_summary(),
            "result_for_new_spin": result,
            "session_score": self.score_summary(),
            "next_top_5_possible_numbers": self.previous_candidates,
            "prediction": prediction,
        }

    def score_summary(self) -> dict[str, Any]:
        wins = sum(1 for result in self.settled_results if result["won"])
        total = len(self.settled_results)
        return {
            "spins_checked": total,
            "wins": wins,
            "losses": total - wins,
            "hit_rate": round(wins / total, 4) if total else 0.0,
        }

    def _combined_history(self) -> list[int]:
        return self.historical_records + self.live_outcomes

    def _next_prediction(self) -> dict[str, Any]:
        history = self._combined_history()
        minimum_history = max(DEFAULT_MIN_HISTORY, int(self.top_n))
        if len(history) < minimum_history:
            raise ValueError(f"Need at least {minimum_history} combined historical/live outcomes before prediction.")
        return build_prediction_response(
            {
                "recent_outcomes": history,
                "top_n": self.top_n,
                "minimum_history": minimum_history,
            },
            engine=self.engine,
        )

    def _history_summary(self) -> dict[str, Any]:
        history = self._combined_history()
        return {
            "historical_record_count": len(self.historical_records),
            "live_outcome_count": len(self.live_outcomes),
            "combined_count": len(history),
            "latest_number": history[-1] if history else None,
        }


def build_live_session(payload: dict[str, Any]) -> LivePredictionSession:
    latest_row_is_latest = bool(payload.get("latest_row_is_latest", True))
    historical_records = _parse_number_sequence(
        payload.get("historical_records", payload.get("history")),
        field_name="historical_records",
        latest_row_is_latest=latest_row_is_latest,
    )
    live_outcomes = _parse_number_sequence(
        payload.get("recent_outcomes", payload.get("live_outcomes")),
        field_name="recent_outcomes",
        latest_row_is_latest=latest_row_is_latest,
    )
    if not historical_records:
        raise ValueError("Start request must include historical_records.")
    if not live_outcomes:
        raise ValueError("Start request must include recent_outcomes, for example the last 15 spins.")
    top_n = int(payload.get("top_n", 5))
    if top_n < 1 or top_n > 37:
        raise ValueError("top_n must be between 1 and 37.")
    return LivePredictionSession(historical_records=historical_records, live_outcomes=live_outcomes, top_n=top_n)
