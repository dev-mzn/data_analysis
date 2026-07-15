"""Supervised ML and ensemble models for roulette candidate ranking."""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Any, Protocol

from roulette_engine.metadata import all_numbers, validate_number
from roulette_engine.metadata import wheel_neighbours

from .features import number_features, number_features_at

try:
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.feature_extraction import DictVectorizer
except ImportError:  # pragma: no cover - covered by fallback environments.
    RandomForestClassifier = None
    DictVectorizer = None


class CandidateRanker(Protocol):
    window: int
    trained_examples: int
    validation_report: dict[str, Any]

    def fit(self, outcomes: list[int]) -> None:
        ...

    def observe(self, history: list[int], actual_next: int) -> None:
        ...

    def predict_probabilities(self, history: list[int]) -> dict[int, float]:
        ...

    def predict_top(self, history: list[int], top_n: int) -> list[dict[str, Any]]:
        ...


@dataclass
class RouletteMLModel:
    """Multinomial Naive Bayes classifier for next-number ranking."""

    window: int
    smoothing: float = 0.7
    class_counts: Counter[int] = field(default_factory=Counter)
    feature_counts: dict[int, Counter[str]] = field(default_factory=lambda: defaultdict(Counter))
    total_feature_counts: Counter[int] = field(default_factory=Counter)
    vocabulary: set[str] = field(default_factory=set)
    trained_examples: int = 0
    validation_report: dict[str, Any] = field(default_factory=dict)

    def fit(self, outcomes: list[int]) -> None:
        self.class_counts.clear()
        self.feature_counts.clear()
        self.total_feature_counts.clear()
        self.vocabulary.clear()
        self.trained_examples = 0
        for idx in range(self.window, len(outcomes)):
            self._observe_features(number_features_at(outcomes, idx, window=self.window), outcomes[idx])

    def observe(self, history: list[int], actual_next: int) -> None:
        self._observe_features(number_features(history, window=self.window), actual_next)

    def _observe_features(self, features: list[str], actual_next: int) -> None:
        label = validate_number(actual_next)
        self.class_counts[label] += 1
        self.trained_examples += 1
        self.vocabulary.update(features)
        self.feature_counts[label].update(features)
        self.total_feature_counts[label] += len(features)

    def predict_scores(self, history: list[int]) -> dict[int, float]:
        if self.trained_examples == 0:
            raise ValueError("Model is not trained.")
        features = number_features(history, window=self.window)
        vocab_size = max(1, len(self.vocabulary))
        class_total = sum(self.class_counts.values())
        scores: dict[int, float] = {}
        for number in all_numbers():
            prior = (self.class_counts[number] + self.smoothing) / (class_total + self.smoothing * 37)
            score = math.log(prior)
            denominator = self.total_feature_counts[number] + self.smoothing * vocab_size
            counts = self.feature_counts[number]
            for token in features:
                score += math.log((counts[token] + self.smoothing) / denominator)
            scores[number] = score
        return scores

    def predict_probabilities(self, history: list[int]) -> dict[int, float]:
        return self._softmax(self.predict_scores(history))

    def predict_top(self, history: list[int], top_n: int) -> list[dict[str, Any]]:
        if top_n < 1 or top_n > 37:
            raise ValueError("top_n must be between 1 and 37.")
        scores = self.predict_scores(history)
        probabilities = self._softmax(scores)
        ranked = sorted(probabilities.items(), key=lambda item: item[1], reverse=True)[:top_n]
        return [
            {
                "rank": rank,
                "number": number,
                "probability": round(probability, 6),
                "model_score": round(scores[number], 6),
            }
            for rank, (number, probability) in enumerate(ranked, start=1)
        ]

    @staticmethod
    def _softmax(scores: dict[int, float]) -> dict[int, float]:
        maximum = max(scores.values())
        exps = {number: math.exp(score - maximum) for number, score in scores.items()}
        total = sum(exps.values()) or 1.0
        return {number: value / total for number, value in exps.items()}


@dataclass
class MarkovTransitionModel:
    """Context-transition learner with backoff from long suffixes to short suffixes."""

    window: int
    max_context: int = 6
    transitions: dict[tuple[int, ...], Counter[int]] = field(default_factory=lambda: defaultdict(Counter))
    global_counts: Counter[int] = field(default_factory=Counter)
    trained_examples: int = 0
    validation_report: dict[str, Any] = field(default_factory=dict)

    def fit(self, outcomes: list[int]) -> None:
        self.transitions.clear()
        self.global_counts.clear()
        self.trained_examples = 0
        for idx in range(1, len(outcomes)):
            self._observe_at(outcomes, idx, outcomes[idx])

    def observe(self, history: list[int], actual_next: int) -> None:
        self._observe_at(history, len(history), actual_next)

    def _observe_at(self, history: list[int], end: int, actual_next: int) -> None:
        label = validate_number(actual_next)
        self.global_counts[label] += 1
        self.trained_examples += 1
        max_size = min(self.max_context, end)
        for size in range(1, max_size + 1):
            self.transitions[tuple(history[end - size:end])][label] += 1

    def predict_probabilities(self, history: list[int]) -> dict[int, float]:
        if self.trained_examples == 0:
            raise ValueError("Model is not trained.")
        scores = {number: 0.01 for number in all_numbers()}
        total_weight = 0.37
        global_total = sum(self.global_counts.values()) or 1
        for number in all_numbers():
            scores[number] += self.global_counts[number] / global_total
        total_weight += 1.0
        max_size = min(self.max_context, len(history))
        for size in range(max_size, 0, -1):
            counts = self.transitions.get(tuple(history[-size:]))
            if not counts:
                continue
            weight = 1.0 + size * 0.65
            count_total = sum(counts.values()) or 1
            for number in all_numbers():
                scores[number] += weight * (counts[number] / count_total)
            total_weight += weight
            if size >= 3:
                break
        normalized = {number: score / total_weight for number, score in scores.items()}
        total = sum(normalized.values()) or 1.0
        return {number: value / total for number, value in normalized.items()}

    def predict_top(self, history: list[int], top_n: int) -> list[dict[str, Any]]:
        probabilities = self.predict_probabilities(history)
        ranked = sorted(probabilities.items(), key=lambda item: item[1], reverse=True)[:top_n]
        return [
            {"rank": rank, "number": number, "probability": round(probability, 6), "model_score": round(probability, 6)}
            for rank, (number, probability) in enumerate(ranked, start=1)
        ]


@dataclass
class AdaptiveRecentModel:
    """Live-focused model combining recent pressure, repeats, transitions, and wheel neighbours."""

    window: int
    max_transition_context: int = 2
    transitions: dict[tuple[int, ...], Counter[int]] = field(default_factory=lambda: defaultdict(Counter))
    global_counts: Counter[int] = field(default_factory=Counter)
    trained_examples: int = 0
    validation_report: dict[str, Any] = field(default_factory=dict)

    def fit(self, outcomes: list[int]) -> None:
        self.transitions.clear()
        self.global_counts.clear()
        self.trained_examples = 0
        for idx in range(1, len(outcomes)):
            self._observe_at(outcomes, idx, outcomes[idx])

    def observe(self, history: list[int], actual_next: int) -> None:
        self._observe_at(history, len(history), actual_next)

    def _observe_at(self, history: list[int], end: int, actual_next: int) -> None:
        label = validate_number(actual_next)
        self.global_counts[label] += 1
        self.trained_examples += 1
        max_size = min(self.max_transition_context, end)
        for size in range(1, max_size + 1):
            self.transitions[tuple(history[end - size:end])][label] += 1

    def predict_probabilities(self, history: list[int]) -> dict[int, float]:
        if self.trained_examples == 0:
            raise ValueError("Model is not trained.")
        scores = {number: 0.01 for number in all_numbers()}
        for recent_window, weight in [(8, 1.8), (15, 1.4), (25, 1.0), (50, 0.6), (100, 0.3)]:
            recent = history[-recent_window:]
            if not recent:
                continue
            counts = Counter(recent)
            for number, count in counts.items():
                scores[number] += weight * count / len(recent)
        latest = history[-1]
        latest_recent_count = Counter(history[-15:])[latest]
        if latest_recent_count >= 2:
            scores[latest] += 0.28 * min(1.0, latest_recent_count / 4)
        scores[latest] -= 0.10
        for radius, weight in [(1, 0.18), (2, 0.12), (3, 0.08)]:
            for number in wheel_neighbours(latest, radius):
                scores[number] += weight
        for size, weight in [(2, 1.2), (1, 1.8)]:
            if len(history) < size:
                continue
            counts = self.transitions.get(tuple(history[-size:]))
            total = sum(counts.values()) if counts else 0
            if not total:
                continue
            for number, count in counts.items():
                scores[number] += weight * count / total
        global_total = sum(self.global_counts.values()) or 1
        for number in all_numbers():
            scores[number] += 0.10 * self.global_counts[number] / global_total
        total = sum(scores.values()) or 1.0
        return {number: value / total for number, value in scores.items()}

    def predict_top(self, history: list[int], top_n: int) -> list[dict[str, Any]]:
        probabilities = self.predict_probabilities(history)
        ranked = sorted(probabilities.items(), key=lambda item: item[1], reverse=True)[:top_n]
        return [
            {"rank": rank, "number": number, "probability": round(probability, 6), "model_score": round(probability, 6)}
            for rank, (number, probability) in enumerate(ranked, start=1)
        ]


@dataclass
class SklearnRandomForestRouletteModel:
    """Random Forest classifier over the same engineered state tokens."""

    window: int
    random_state: int = 7
    trained_examples: int = 0
    validation_report: dict[str, Any] = field(default_factory=dict)
    vectorizer: Any = None
    classifier: Any = None

    @property
    def available(self) -> bool:
        return RandomForestClassifier is not None and DictVectorizer is not None

    def fit(self, outcomes: list[int]) -> None:
        if not self.available:
            raise ValueError("scikit-learn is not installed; Random Forest model is unavailable.")
        rows = []
        labels = []
        for idx in range(self.window, len(outcomes)):
            rows.append(self._feature_dict_at(outcomes, idx))
            labels.append(validate_number(outcomes[idx]))
        if not rows:
            raise ValueError("Not enough rows to train Random Forest.")
        self.vectorizer = DictVectorizer(sparse=True)
        matrix = self.vectorizer.fit_transform(rows)
        self.classifier = RandomForestClassifier(
            n_estimators=80,
            max_depth=14,
            min_samples_leaf=2,
            class_weight="balanced_subsample",
            random_state=self.random_state,
            n_jobs=-1,
        )
        self.classifier.fit(matrix, labels)
        self.trained_examples = len(labels)

    def observe(self, history: list[int], actual_next: int) -> None:
        validate_number(actual_next)
        # Random Forest is intentionally kept fixed during the live loop for low latency.
        # The ensemble's Naive Bayes and Markov components adapt online each spin.
        return

    def predict_probabilities(self, history: list[int]) -> dict[int, float]:
        if self.classifier is None or self.vectorizer is None:
            raise ValueError("Random Forest model is not trained.")
        matrix = self.vectorizer.transform([self._feature_dict(history)])
        raw = self.classifier.predict_proba(matrix)[0]
        probabilities = {number: 0.0001 for number in all_numbers()}
        for cls, value in zip(self.classifier.classes_, raw):
            probabilities[int(cls)] = float(value) + 0.0001
        total = sum(probabilities.values()) or 1.0
        return {number: value / total for number, value in probabilities.items()}

    def predict_top(self, history: list[int], top_n: int) -> list[dict[str, Any]]:
        probabilities = self.predict_probabilities(history)
        ranked = sorted(probabilities.items(), key=lambda item: item[1], reverse=True)[:top_n]
        return [
            {"rank": rank, "number": number, "probability": round(probability, 6), "model_score": round(probability, 6)}
            for rank, (number, probability) in enumerate(ranked, start=1)
        ]

    def _feature_dict(self, history: list[int]) -> dict[str, int]:
        return {token: 1 for token in number_features(history, window=self.window)}

    def _feature_dict_at(self, history: list[int], end: int) -> dict[str, int]:
        return {token: 1 for token in number_features_at(history, end, window=self.window)}


@dataclass
class EnsembleRouletteMLModel:
    """Weighted ensemble of independently validated candidate rankers."""

    window: int
    components: list[tuple[str, CandidateRanker, float]]
    trained_examples: int
    validation_report: dict[str, Any] = field(default_factory=dict)

    def fit(self, outcomes: list[int]) -> None:
        for _, model, _ in self.components:
            model.fit(outcomes)
        self.trained_examples = max((model.trained_examples for _, model, _ in self.components), default=0)

    def observe(self, history: list[int], actual_next: int) -> None:
        for _, model, _ in self.components:
            model.observe(history, actual_next)
        self.trained_examples = max((model.trained_examples for _, model, _ in self.components), default=self.trained_examples)

    def predict_probabilities(self, history: list[int]) -> dict[int, float]:
        combined = {number: 0.0 for number in all_numbers()}
        total_weight = sum(weight for _, _, weight in self.components) or 1.0
        for _, model, weight in self.components:
            probabilities = model.predict_probabilities(history)
            for number, probability in probabilities.items():
                combined[number] += weight * probability
        total = sum(combined.values()) or total_weight
        return {number: value / total for number, value in combined.items()}

    def predict_top(self, history: list[int], top_n: int) -> list[dict[str, Any]]:
        probabilities = self.predict_probabilities(history)
        component_rankings = {
            name: [item["number"] for item in model.predict_top(history, min(top_n, 10))]
            for name, model, _ in self.components
        }
        ranked = sorted(probabilities.items(), key=lambda item: item[1], reverse=True)[:top_n]
        return [
            {
                "rank": rank,
                "number": number,
                "probability": round(probability, 6),
                "model_score": round(probability, 6),
                "supporting_models": [
                    name for name, numbers in component_rankings.items() if number in numbers[:top_n]
                ],
            }
            for rank, (number, probability) in enumerate(ranked, start=1)
        ]


def evaluate_model(
    model: CandidateRanker,
    outcomes: list[int],
    *,
    top_n: int,
    start: int,
    validation_limit: int = 2000,
) -> dict[str, Any]:
    hits = 0
    total = 0
    eval_start = max(start, model.window)
    if validation_limit:
        eval_start = max(eval_start, len(outcomes) - validation_limit)
    for idx in range(eval_start, len(outcomes)):
        ranked = [item["number"] for item in model.predict_top(outcomes[:idx], top_n)]
        hits += int(outcomes[idx] in ranked)
        total += 1
    return {
        "predictions": total,
        "hits": hits,
        "hit_rate": round(hits / total, 4) if total else 0.0,
        "baseline_hit_rate": round(top_n / 37, 4),
    }


def _component_weight(report: dict[str, Any], top_n: int) -> float:
    baseline = top_n / 37
    edge = max(0.0, report["hit_rate"] - baseline)
    return 0.10 + edge * 4.0


def _train_component_candidates(
    outcomes: list[int],
    *,
    candidate_windows: tuple[int, ...],
    validation_fraction: float,
    smoothing: float,
    top_n: int,
    validation_limit: int,
    model_types: tuple[str, ...],
) -> list[tuple[str, CandidateRanker, dict[str, Any]]]:
    split = max(max(candidate_windows) + 1, int(len(outcomes) * (1 - validation_fraction)))
    trained: list[tuple[str, CandidateRanker, dict[str, Any]]] = []
    for window in candidate_windows:
        if split <= window:
            continue
        candidates: list[tuple[str, CandidateRanker]] = []
        if "adaptive_recent" in model_types:
            candidates.append(("adaptive_recent", AdaptiveRecentModel(window=window)))
        if "naive_bayes" in model_types:
            candidates.append(("naive_bayes", RouletteMLModel(window=window, smoothing=smoothing)))
        if "markov_transition" in model_types:
            candidates.append(("markov_transition", MarkovTransitionModel(window=window, max_context=min(6, window))))
        if "random_forest" in model_types and RandomForestClassifier is not None and DictVectorizer is not None:
            candidates.append(("random_forest", SklearnRandomForestRouletteModel(window=window)))
        for name, model in candidates:
            model.fit(outcomes[:split])
            report = evaluate_model(model, outcomes, top_n=top_n, start=split, validation_limit=validation_limit)
            trained.append((name, model, {"window": window, **report}))
    return trained


def train_best_model(
    outcomes: list[int],
    *,
    candidate_windows: tuple[int, ...] = (10, 15, 25, 40),
    validation_fraction: float = 0.25,
    smoothing: float = 0.7,
    top_n: int = 5,
    validation_limit: int = 2000,
    model_types: tuple[str, ...] = ("adaptive_recent", "naive_bayes", "markov_transition", "random_forest"),
) -> CandidateRanker:
    if len(outcomes) < max(candidate_windows) + 10:
        raise ValueError("Not enough outcomes for ML training and validation.")
    candidates = _train_component_candidates(
        outcomes,
        candidate_windows=candidate_windows,
        validation_fraction=validation_fraction,
        smoothing=smoothing,
        top_n=top_n,
        validation_limit=validation_limit,
        model_types=model_types,
    )
    if not candidates:
        raise ValueError("Could not train any candidate ML model.")
    ranked = sorted(candidates, key=lambda item: (item[2]["hit_rate"], -item[2]["window"]), reverse=True)
    selected = ranked[: min(4, len(ranked))]
    components: list[tuple[str, CandidateRanker, float]] = []
    component_reports = []
    for name, model, report in selected:
        model.fit(outcomes)
        weight = _component_weight(report, top_n)
        components.append((name, model, weight))
        component_reports.append({"name": name, "weight": round(weight, 4), **report})
    best_window = selected[0][1].window
    ensemble = EnsembleRouletteMLModel(
        window=best_window,
        components=components,
        trained_examples=max(model.trained_examples for _, model, _ in components),
    )
    ensemble.validation_report = {
        "model_type": "weighted_ensemble",
        "selected_window": best_window,
        "top_n": top_n,
        "candidate_windows": list(candidate_windows),
        "components": component_reports,
        "model_types_requested": list(model_types),
        "sklearn_random_forest_available": RandomForestClassifier is not None and DictVectorizer is not None,
    }
    return ensemble
