"""Interactive/live ML prediction session."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from roulette_engine.metadata import SAFETY_NOTE, validate_number

from .model import CandidateRanker


@dataclass
class RouletteMLLiveSession:
    model: CandidateRanker
    history: list[int]
    top_n: int
    previous_candidates: list[int] = field(default_factory=list)
    results: list[dict[str, Any]] = field(default_factory=list)

    def start(self) -> dict[str, Any]:
        self.previous_candidates = [item["number"] for item in self.model.predict_top(self.history, self.top_n)]
        return self._response(None)

    def record_spin(self, number: int) -> dict[str, Any]:
        actual = validate_number(number)
        if not self.previous_candidates:
            self.start()
        result = {
            "actual_number": actual,
            "previous_candidates": list(self.previous_candidates),
            "won": actual in self.previous_candidates,
            "outcome": "win" if actual in self.previous_candidates else "loss",
        }
        self.model.observe(self.history, actual)
        self.history.append(actual)
        self.results.append(result)
        self.previous_candidates = [item["number"] for item in self.model.predict_top(self.history, self.top_n)]
        return self._response(result)

    def score(self) -> dict[str, Any]:
        total = len(self.results)
        wins = sum(1 for result in self.results if result["won"])
        loss_streaks: list[int] = []
        current_loss_streak = 0
        for result in self.results:
            if result["won"]:
                loss_streaks.append(current_loss_streak)
                current_loss_streak = 0
            else:
                current_loss_streak += 1
        loss_streaks.append(current_loss_streak)
        positive_loss_streaks = [streak for streak in loss_streaks if streak > 0]
        return {
            "spins_checked": total,
            "wins": wins,
            "losses": total - wins,
            "hit_rate": round(wins / total, 4) if total else 0.0,
            "current_loss_streak": current_loss_streak,
            "max_loss_streak": max(loss_streaks) if loss_streaks else 0,
            "average_loss_streak": round(sum(positive_loss_streaks) / len(positive_loss_streaks), 4)
            if positive_loss_streaks
            else 0.0,
        }

    def _response(self, result: dict[str, Any] | None) -> dict[str, Any]:
        ranked = self.model.predict_top(self.history, self.top_n)
        return {
            "mode": "ml_live_session",
            "safety_note": SAFETY_NOTE,
            "latest_10_numbers": self.history[-10:],
            "result_for_new_spin": result,
            "session_score": self.score(),
            "next_candidates": [item["number"] for item in ranked],
            "candidate_details": ranked,
            "model": {
                "type": self.model.validation_report.get("model_type", self.model.__class__.__name__),
                "window": self.model.window,
                "trained_examples": self.model.trained_examples,
                "validation_report": self.model.validation_report,
            },
        }
