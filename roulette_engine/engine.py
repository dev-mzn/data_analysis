"""Roulette analytics, scoring, and walk-forward backtesting engine."""

from __future__ import annotations

import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from statistics import mean, median
from typing import Any

from .metadata import BLACK_NUMBERS, RED_NUMBERS, SECTORS, SAFETY_NOTE, all_numbers, arcs_of, build_arcs
from .metadata import column_of, colour_of, dozen_of, low_high_of, odd_even_of, sectors_of
from .metadata import validate_number, wheel_distance, wheel_neighbours
from .patterns import Pattern, detect_patterns, historical_pattern_next_distribution, symbolic_value
from .state_analysis import score_state_pressure

WINDOWS = (3, 4, 5, 10, 15, 25, 50)
GROUP_SIZES = (5, 8, 10, 12, 15, 18)


@dataclass
class ScoreDetail:
    number: int
    final_score: float
    components: dict[str, float]
    supports: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass
class Prediction:
    scores: dict[int, ScoreDetail]
    active_patterns: list[Pattern]
    pressure_dashboard: dict[str, Any]
    similar_matches: list[dict[str, Any]]
    state_pressure_dashboard: dict[str, Any] = field(default_factory=dict)
    state_continuation_correction: dict[str, Any] = field(default_factory=dict)

    def top(self, n: int) -> list[ScoreDetail]:
        return sorted(self.scores.values(), key=lambda item: item.final_score, reverse=True)[:n]


class RouletteEngine:
    """Online adaptive roulette state scoring engine.

    It intentionally treats the output as analytics and backtesting evidence, not prediction certainty.
    """

    base_weights = {
        "factor_pressure": 0.16,
        "pattern": 0.25,
        "wheel_sector_arc": 0.15,
        "hot_gap": 0.11,
        "similar_state": 0.19,
        "state_pressure": 0.05,
        "adaptive_layer_performance": 0.09,
    }

    def __init__(
        self,
        *,
        arc_defs: dict[str, tuple[int, int]] | None = None,
        minimum_pattern_sample: int = 3,
        similarity_threshold: float = 0.65,
        performance_window: int = 50,
        random_seed: int = 7,
    ) -> None:
        self.arcs = build_arcs(arc_defs)
        self.minimum_pattern_sample = minimum_pattern_sample
        self.similarity_threshold = similarity_threshold
        self.performance_window = performance_window
        self.random = random.Random(random_seed)

    def validation_report(self, outcomes: list[int]) -> dict[str, Any]:
        for value in outcomes:
            validate_number(value)
        return {
            "valid": True,
            "cleaned_outcome_count": len(outcomes),
            "oldest_first_newest_last": True,
            "safety_note": SAFETY_NOTE,
            "wheel_order_size": 37,
            "custom_arcs": self.arcs,
        }

    def predict(self, history: list[int], layer_weights: dict[str, float] | None = None) -> Prediction:
        if not history:
            raise ValueError("At least one historical outcome is required.")
        for value in history:
            validate_number(value)
        weights = layer_weights or self.base_weights
        pressure = self.factor_pressure(history)
        pressure_scores, pressure_notes, contradictions = self._score_factor_pressure(pressure)
        pattern_scores, pattern_notes, patterns = self._score_patterns(history)
        wheel_scores, wheel_notes = self._score_wheel_sector_arc(history, pressure)
        hot_gap_scores, hot_gap_notes = self._score_hot_gap(history)
        similar_scores, similar_notes, similar_matches = self._score_similar_state(history)
        transition_scores, transition_notes = self._score_transitions(history)
        state_scores, state_notes, state_dashboard, state_lookup = score_state_pressure(history, self.arcs)

        component_maps = {
            "factor_pressure": pressure_scores,
            "pattern": pattern_scores,
            "wheel_sector_arc": self._blend_maps(wheel_scores, transition_scores, 0.8, 0.2),
            "hot_gap": hot_gap_scores,
            "similar_state": similar_scores,
            "state_pressure": state_scores,
            "adaptive_layer_performance": {n: 0.5 for n in all_numbers()},
        }
        normalized = {name: self._normalize(values) for name, values in component_maps.items()}
        # State pressure is useful as confirmation, but noisy as a standalone selector.
        # It only contributes strongly when another evidence layer already supports the number.
        for number in all_numbers():
            confirmation = max(
                normalized["pattern"].get(number, 0.0),
                normalized["wheel_sector_arc"].get(number, 0.0),
                normalized["hot_gap"].get(number, 0.0),
                normalized["similar_state"].get(number, 0.0),
            )
            if confirmation < 0.35:
                normalized["state_pressure"][number] *= 0.20
            else:
                normalized["state_pressure"][number] *= confirmation
        details: dict[int, ScoreDetail] = {}
        for number in all_numbers():
            raw = sum(weights[name] * normalized[name].get(number, 0.0) for name in weights)
            penalty = min(0.12, contradictions.get(number, 0.0))
            final = max(0.0, min(1.0, raw - penalty))
            supports = []
            warnings = []
            for note_map in [pressure_notes, pattern_notes, wheel_notes, hot_gap_notes, similar_notes, state_notes, transition_notes]:
                supports.extend(note_map.get(number, []))
            if penalty:
                warnings.append(f"contradiction penalty {penalty:.3f} from active pressure factors")
            details[number] = ScoreDetail(
                number=number,
                final_score=round(final, 4),
                components={name: round(normalized[name].get(number, 0.0), 4) for name in normalized},
                supports=supports[:10],
                warnings=warnings,
            )
        return Prediction(details, patterns, pressure, similar_matches, state_dashboard, state_lookup)

    def factor_pressure(self, history: list[int]) -> dict[str, Any]:
        dashboard: dict[str, Any] = {}
        windows = list(WINDOWS) + ["all"]
        for window in windows:
            recent = history if window == "all" else history[-int(window):]
            if not recent:
                continue
            dashboard[str(window)] = {
                "hot_numbers": Counter(recent).most_common(10),
                "cold_numbers": [n for n in all_numbers() if n not in Counter(recent)],
                "dozen": self._distribution(recent, "dozen"),
                "column": self._distribution(recent, "column"),
                "street": self._distribution(recent, "street"),
                "colour": self._distribution(recent, "colour"),
                "odd_even": self._distribution(recent, "odd_even"),
                "low_high": self._distribution(recent, "low_high"),
                "sector": self._distribution(recent, "sector"),
                "arc": self._distribution(recent, "custom_arc"),
                "repeat_frequency": self._repeat_frequency(recent),
                "wheel_distance": self._distance_summary(recent, wheel=True),
                "numeric_distance": self._distance_summary(recent, wheel=False),
                "gap_distribution": self._gap_distribution(recent),
            }
        return dashboard

    def backtest(self, outcomes: list[int], *, warmup: int = 50, random_simulations: int = 1000) -> dict[str, Any]:
        if len(outcomes) <= warmup:
            raise ValueError(f"Need more than warmup={warmup} outcomes for backtesting.")
        layer_weights = dict(self.base_weights)
        layer_hits: dict[str, list[int]] = defaultdict(list)
        results = {size: {"hits": 0, "misses": 0, "hit_flags": []} for size in GROUP_SIZES}
        predictions = 0
        for idx in range(warmup, len(outcomes)):
            history = outcomes[:idx]
            actual = outcomes[idx]
            prediction = self.predict(history, layer_weights)
            rankings = prediction.top(max(GROUP_SIZES))
            ranked_numbers = [item.number for item in rankings]
            predictions += 1
            for size in GROUP_SIZES:
                hit = int(actual in ranked_numbers[:size])
                results[size]["hits"] += hit
                results[size]["misses"] += 1 - hit
                results[size]["hit_flags"].append(hit)
            for layer in self.base_weights:
                layer_ranked = sorted(
                    prediction.scores.values(),
                    key=lambda detail: detail.components.get(layer, 0.0),
                    reverse=True,
                )
                layer_hit = int(actual in [detail.number for detail in layer_ranked[:12]])
                layer_hits[layer].append(layer_hit)
                layer_hits[layer] = layer_hits[layer][-self.performance_window:]
            layer_weights = self._adapt_weights(layer_hits)
        table = {}
        for size, data in results.items():
            flags = data["hit_flags"]
            hits = data["hits"]
            baseline = size / 37
            stake = size * predictions
            returns = hits * 36
            random_rates = self._random_baseline(len(flags), size, random_simulations)
            hit_rate = hits / predictions
            table[size] = {
                "total_predictions": predictions,
                "bets": predictions,
                "hits": hits,
                "misses": data["misses"],
                "hit_rate": round(hit_rate, 4),
                "baseline": round(baseline, 4),
                "expected_hits": round(predictions * baseline, 2),
                "edge_vs_baseline": round(hit_rate - baseline, 4),
                "stake": stake,
                "return": returns,
                "profit": returns - stake,
                "ROI": round((returns - stake) / stake, 4) if stake else 0,
                **self._loss_streak_stats(flags),
                "random_average_hit_rate": round(mean(random_rates), 4),
                "algorithm_percentile_vs_random": round(sum(rate <= hit_rate for rate in random_rates) / len(random_rates), 4),
            }
        best_group_size = max(table, key=lambda size: (table[size]["ROI"], table[size]["hit_rate"]))
        return {
            "safety_note": SAFETY_NOTE,
            "strategy_backtest_table": table,
            "best_group_size": best_group_size,
            "final_layer_weights": layer_weights,
            "shuffle_test": self.shuffle_test(outcomes, warmup=warmup),
            "train_test_split": self.train_test_split(outcomes, warmup=warmup),
            "final_30_percent_walk_forward": self.final_walk_forward_validation(outcomes),
        }

    def report(self, outcomes: list[int], *, warmup: int | None = None) -> dict[str, Any]:
        validation = self.validation_report(outcomes)
        prediction = self.predict(outcomes)
        top5 = prediction.top(5)
        top8 = prediction.top(8)
        top12 = prediction.top(12)
        result = {
            "safety_note": SAFETY_NOTE,
            "metadata_validation_report": validation,
            "cleaned_outcome_count": len(outcomes),
            "latest_outcome_summary": self._latest_summary(outcomes[-1]),
            "current_factor_pressure_dashboard": prediction.pressure_dashboard,
            "current_state_pressure_analysis": prediction.state_pressure_dashboard,
            "current_continuation_correction_analysis": prediction.state_continuation_correction,
            "current_active_pattern_dashboard": [pattern.__dict__ for pattern in prediction.active_patterns],
            "current_arc_sector_pressure": prediction.pressure_dashboard.get("25", {}),
            "top_5_candidate_numbers": [detail.number for detail in top5],
            "top_8_candidate_numbers": [detail.number for detail in top8],
            "top_12_candidate_numbers": [detail.number for detail in top12],
            "candidate_explanations": {detail.number: self._explain(detail) for detail in top12},
        }
        if warmup is not None and len(outcomes) > warmup:
            result.update(self.backtest(outcomes, warmup=warmup))
        return result

    def shuffle_test(self, outcomes: list[int], *, warmup: int = 50) -> dict[str, Any]:
        shuffled = list(outcomes)
        self.random.shuffle(shuffled)
        if len(shuffled) <= warmup:
            return {"skipped": True}
        small = self._quick_hit_rate(shuffled, warmup, 12)
        return {"group_size": 12, "hit_rate": round(small, 4), "interpretation": "Edge should weaken on shuffled data if sequence state matters."}

    def train_test_split(self, outcomes: list[int], *, warmup: int = 50) -> dict[str, Any]:
        split = max(warmup + 1, int(len(outcomes) * 0.7))
        if split >= len(outcomes):
            return {"skipped": True}
        hits = total = 0
        for idx in range(split, len(outcomes)):
            prediction = self.predict(outcomes[:idx])
            hits += int(outcomes[idx] in [d.number for d in prediction.top(12)])
            total += 1
        return {"train_size": split, "test_size": total, "group_size": 12, "hit_rate": round(hits / total, 4) if total else 0}

    def final_walk_forward_validation(self, outcomes: list[int]) -> dict[str, Any]:
        start = max(1, int(len(outcomes) * 0.7))
        hits = total = 0
        for idx in range(start, len(outcomes)):
            if idx < 25:
                continue
            prediction = self.predict(outcomes[:idx])
            hits += int(outcomes[idx] in [d.number for d in prediction.top(12)])
            total += 1
        return {"start_index": start, "group_size": 12, "hit_rate": round(hits / total, 4) if total else 0, "predictions": total}

    def _distribution(self, outcomes: list[int], dimension: str) -> dict[Any, dict[str, float]]:
        counts: Counter[Any] = Counter()
        for number in outcomes:
            if dimension == "sector":
                for sector in sectors_of(number):
                    counts[sector] += 1
            elif dimension == "custom_arc":
                for arc in arcs_of(number, self.arcs):
                    counts[arc] += 1
            else:
                counts[symbolic_value(number, dimension, self.arcs)] += 1
        expected = self._expected_probabilities(dimension)
        rows = {}
        for value, expected_probability in expected.items():
            recent_probability = counts[value] / len(outcomes)
            rows[value] = {
                "count": counts[value],
                "expected_probability": round(expected_probability, 4),
                "recent_probability": round(recent_probability, 4),
                "pressure": round(recent_probability - expected_probability, 4),
                "pressure_ratio": round(recent_probability / expected_probability, 4) if expected_probability else 0,
            }
        return rows

    def _expected_probabilities(self, dimension: str) -> dict[Any, float]:
        if dimension == "number":
            return {n: 1 / 37 for n in all_numbers()}
        if dimension == "colour":
            return {"red": 18 / 37, "black": 18 / 37, "green": 1 / 37}
        if dimension == "odd_even":
            return {"odd": 18 / 37, "even": 18 / 37, "zero": 1 / 37}
        if dimension == "low_high":
            return {"low": 18 / 37, "high": 18 / 37, "zero": 1 / 37}
        if dimension == "dozen":
            return {1: 12 / 37, 2: 12 / 37, 3: 12 / 37, None: 1 / 37}
        if dimension == "column":
            return {1: 12 / 37, 2: 12 / 37, 3: 12 / 37, None: 1 / 37}
        if dimension == "street":
            base = {i: 3 / 37 for i in range(1, 13)}
            base[None] = 1 / 37
            return base
        if dimension == "sector":
            return {name: len(values) / 37 for name, values in SECTORS.items()}
        if dimension == "custom_arc":
            return {name: len(values) / 37 for name, values in self.arcs.items()}
        return {}

    def _score_factor_pressure(self, dashboard: dict[str, Any]) -> tuple[dict[int, float], dict[int, list[str]], dict[int, float]]:
        scores = {n: 0.0 for n in all_numbers()}
        notes = defaultdict(list)
        contradictions = defaultdict(float)
        current = dashboard.get("25") or dashboard.get("all") or {}
        dimensions = ["dozen", "column", "colour", "odd_even", "low_high", "sector", "arc"]
        for dimension in dimensions:
            for value, row in current.get(dimension, {}).items():
                pressure = row["pressure"]
                if pressure <= 0:
                    continue
                for number in all_numbers():
                    belongs = self._number_belongs(number, dimension, value)
                    if belongs:
                        scores[number] += pressure
                        notes[number].append(f"matches high-pressure {dimension}={value}")
                    else:
                        contradictions[number] += min(0.01, pressure * 0.02)
        return scores, notes, contradictions

    def _score_patterns(self, history: list[int]) -> tuple[dict[int, float], dict[int, list[str]], list[Pattern]]:
        scores = {n: 0.0 for n in all_numbers()}
        notes = defaultdict(list)
        active = detect_patterns(history, self.arcs)
        search_history = history[:-1]
        for pattern in active:
            dist = historical_pattern_next_distribution(search_history, pattern, self.arcs)
            sample = sum(dist.values())
            if sample < self.minimum_pattern_sample:
                continue
            for number, count in dist.items():
                observed = count / sample
                edge = observed - (1 / 37)
                recency_weight = 1.0
                sample_weight = min(1.0, sample / 20)
                confidence = sample_weight * edge * recency_weight
                if edge > 0 and confidence > 0.002:
                    scores[number] += confidence
                    notes[number].append(f"historical {pattern.pattern_type} on {pattern.dimension} followed by {number} in {sample} samples")
        return scores, notes, active

    def _score_wheel_sector_arc(self, history: list[int], pressure: dict[str, Any]) -> tuple[dict[int, float], dict[int, list[str]]]:
        scores = {n: 0.0 for n in all_numbers()}
        notes = defaultdict(list)
        latest = history[-1]
        for radius, weight in [(1, 0.35), (2, 0.25), (3, 0.15), (4, 0.1), (5, 0.05)]:
            for number in wheel_neighbours(latest, radius):
                scores[number] += weight
                notes[number].append(f"wheel neighbour within +/-{radius} of latest {latest}")
        recent = history[-10:]
        distances = [wheel_distance(a, b) for a, b in zip(recent, recent[1:])]
        if distances:
            avg_distance = mean(distances)
            for number in all_numbers():
                dist = wheel_distance(latest, number)
                if abs(dist - avg_distance) <= 2:
                    scores[number] += 0.25
                    notes[number].append(f"matches recent wheel-distance band around {avg_distance:.1f}")
        for arc, row in (pressure.get("25", {}).get("arc", {}) or {}).items():
            if row["pressure"] > 0:
                for number in self.arcs[arc]:
                    scores[number] += row["pressure"]
                    notes[number].append(f"belongs to active custom arc {arc}")
        for sector, row in (pressure.get("25", {}).get("sector", {}) or {}).items():
            if row["pressure"] > 0:
                for number in SECTORS[sector]:
                    scores[number] += row["pressure"]
                    notes[number].append(f"belongs to active sector {sector}")
        return scores, notes

    def _score_hot_gap(self, history: list[int]) -> tuple[dict[int, float], dict[int, list[str]]]:
        scores = {n: 0.0 for n in all_numbers()}
        notes = defaultdict(list)
        recent_counts = Counter(history[-25:])
        all_counts = Counter(history)
        for number in all_numbers():
            recent_freq = recent_counts[number] / min(25, len(history))
            all_freq = all_counts[number] / len(history)
            current_gap = self._current_gap(history, number)
            average_gap = self._average_gap(history, number)
            gap_ratio = current_gap / average_gap if average_gap else 0
            rhythm = self._gap_rhythm_similarity(history, number, current_gap)
            score = recent_freq * 0.45 + all_freq * 0.25 + rhythm * 0.25
            if gap_ratio > 0.8 and (recent_freq > 0 or rhythm > 0.25):
                score += min(0.15, gap_ratio / 20)
                notes[number].append(f"positive gap rhythm; current gap {current_gap}, average gap {average_gap:.1f}")
            if recent_freq:
                notes[number].append(f"recent frequency {recent_counts[number]} in last 25")
            scores[number] = score
        return scores, notes

    def _score_similar_state(self, history: list[int]) -> tuple[dict[int, float], dict[int, list[str]], list[dict[str, Any]]]:
        scores = {n: 0.0 for n in all_numbers()}
        notes = defaultdict(list)
        if len(history) < 52:
            return scores, notes, []
        current = self._fingerprint(history[-25:])
        matches = []
        for start in range(0, len(history) - 50):
            window = history[start:start + 25]
            next_index = start + 25
            if next_index >= len(history):
                continue
            similarity = self._fingerprint_similarity(current, self._fingerprint(window))
            if similarity >= self.similarity_threshold:
                next_number = history[next_index]
                matches.append({"start": start, "next_number": next_number, "similarity": round(similarity, 4)})
                scores[next_number] += similarity
                notes[next_number].append(f"appeared after similar 25-spin state at index {start} ({similarity:.2f})")
                for sector in sectors_of(next_number):
                    for number in SECTORS[sector]:
                        scores[number] += similarity * 0.12
                        notes[number].append(f"similar-state sector support via {sector}")
                for arc in arcs_of(next_number, self.arcs):
                    for number in self.arcs[arc]:
                        scores[number] += similarity * 0.08
                        notes[number].append(f"similar-state arc support via {arc}")
                dz = dozen_of(next_number)
                for number in all_numbers():
                    if dozen_of(number) == dz:
                        scores[number] += similarity * 0.05
                for number in wheel_neighbours(next_number, 2):
                    scores[number] += similarity * 0.06
        return scores, notes, matches

    def _score_transitions(self, history: list[int]) -> tuple[dict[int, float], dict[int, list[str]]]:
        scores = {n: 0.0 for n in all_numbers()}
        notes = defaultdict(list)
        dimensions = ["dozen", "column", "street", "colour", "odd_even", "sector", "custom_arc"]
        for dimension in dimensions:
            current = symbolic_value(history[-1], dimension, self.arcs)
            next_counts: Counter[Any] = Counter()
            total = 0
            for a, b in zip(history, history[1:]):
                if symbolic_value(a, dimension, self.arcs) == current:
                    next_counts[symbolic_value(b, dimension, self.arcs)] += 1
                    total += 1
            if total < 3:
                continue
            for value, count in next_counts.items():
                probability = count / total
                expected = self._expected_probabilities(dimension).get(value, 1 / 37)
                if probability <= expected:
                    continue
                edge = probability - expected
                for number in all_numbers():
                    if self._number_belongs(number, "arc" if dimension == "custom_arc" else dimension, value):
                        scores[number] += edge
                        notes[number].append(f"transition support {dimension} {current}->{value}")
        return scores, notes

    def _number_belongs(self, number: int, dimension: str, value: Any) -> bool:
        if dimension == "dozen":
            return dozen_of(number) == value
        if dimension == "column":
            return column_of(number) == value
        if dimension == "street":
            return symbolic_value(number, "street", self.arcs) == value
        if dimension == "colour":
            return colour_of(number) == value
        if dimension == "odd_even":
            return odd_even_of(number) == value
        if dimension == "low_high":
            return low_high_of(number) == value
        if dimension == "sector":
            return value in sectors_of(number)
        if dimension == "arc":
            return value in arcs_of(number, self.arcs)
        return False

    def _fingerprint(self, window: list[int]) -> dict[str, Any]:
        counts = Counter(window)
        vector = [counts[n] for n in all_numbers()]
        return {
            "number_vector": vector,
            "colour": [colour_of(n) for n in window],
            "odd_even": [odd_even_of(n) for n in window],
            "low_high": [low_high_of(n) for n in window],
            "dozen": [dozen_of(n) for n in window],
            "column": [column_of(n) for n in window],
            "street": [symbolic_value(n, "street", self.arcs) for n in window],
            "sector": [symbolic_value(n, "sector", self.arcs) for n in window],
            "arc": [symbolic_value(n, "custom_arc", self.arcs) for n in window],
            "wheel_distance": [wheel_distance(a, b) for a, b in zip(window, window[1:])],
            "gap_rhythm": [self._current_gap(window[:idx], n) if idx else 0 for idx, n in enumerate(window)],
        }

    def _fingerprint_similarity(self, left: dict[str, Any], right: dict[str, Any]) -> float:
        vector_score = self._cosine(left["number_vector"], right["number_vector"])
        sequence_keys = ["colour", "odd_even", "low_high", "dozen", "column", "street", "sector", "arc"]
        sequence_score = mean(self._match_percentage(left[key], right[key]) for key in sequence_keys)
        distance_score = self._distance_similarity(left["wheel_distance"], right["wheel_distance"])
        gap_score = self._distance_similarity(left["gap_rhythm"], right["gap_rhythm"])
        return 0.35 * vector_score + 0.35 * sequence_score + 0.2 * distance_score + 0.1 * gap_score

    @staticmethod
    def _cosine(left: list[float], right: list[float]) -> float:
        dot = sum(a * b for a, b in zip(left, right))
        lnorm = math.sqrt(sum(a * a for a in left))
        rnorm = math.sqrt(sum(b * b for b in right))
        return dot / (lnorm * rnorm) if lnorm and rnorm else 0.0

    @staticmethod
    def _match_percentage(left: list[Any], right: list[Any]) -> float:
        if not left or len(left) != len(right):
            return 0.0
        return sum(a == b for a, b in zip(left, right)) / len(left)

    @staticmethod
    def _distance_similarity(left: list[float], right: list[float]) -> float:
        if not left or len(left) != len(right):
            return 0.0
        max_distance = max(max(left, default=0), max(right, default=0), 1)
        diffs = [abs(a - b) / max_distance for a, b in zip(left, right)]
        return max(0.0, 1.0 - mean(diffs))

    @staticmethod
    def _normalize(values: dict[int, float]) -> dict[int, float]:
        minimum = min(values.values()) if values else 0
        maximum = max(values.values()) if values else 0
        if maximum == minimum:
            return {n: 0.5 for n in values}
        return {n: (value - minimum) / (maximum - minimum) for n, value in values.items()}

    @staticmethod
    def _blend_maps(left: dict[int, float], right: dict[int, float], lw: float, rw: float) -> dict[int, float]:
        return {n: left.get(n, 0.0) * lw + right.get(n, 0.0) * rw for n in all_numbers()}

    def _adapt_weights(self, layer_hits: dict[str, list[int]]) -> dict[str, float]:
        adjusted = {}
        baseline = 12 / 37
        for layer, weight in self.base_weights.items():
            values = layer_hits.get(layer, [])
            hit_rate = mean(values) if values else baseline
            delta = 0.02 if hit_rate > baseline else -0.02
            adjusted[layer] = max(0.05, min(0.35, weight + delta))
        total = sum(adjusted.values())
        return {layer: value / total for layer, value in adjusted.items()}

    def _repeat_frequency(self, outcomes: list[int]) -> float:
        if len(outcomes) < 2:
            return 0.0
        return sum(a == b for a, b in zip(outcomes, outcomes[1:])) / (len(outcomes) - 1)

    def _distance_summary(self, outcomes: list[int], *, wheel: bool) -> dict[str, float]:
        if len(outcomes) < 2:
            return {"average": 0, "max": 0}
        distances = [wheel_distance(a, b) if wheel else abs(b - a) for a, b in zip(outcomes, outcomes[1:])]
        return {"average": round(mean(distances), 4), "max": max(distances)}

    def _gap_distribution(self, outcomes: list[int]) -> dict[int, int]:
        return {number: self._current_gap(outcomes, number) for number in all_numbers()}

    @staticmethod
    def _current_gap(history: list[int], number: int) -> int:
        for idx in range(len(history) - 1, -1, -1):
            if history[idx] == number:
                return len(history) - 1 - idx
        return len(history)

    @staticmethod
    def _average_gap(history: list[int], number: int) -> float:
        positions = [idx for idx, value in enumerate(history) if value == number]
        if len(positions) < 2:
            return 37.0
        return mean(b - a for a, b in zip(positions, positions[1:]))

    @staticmethod
    def _gap_rhythm_similarity(history: list[int], number: int, current_gap: int) -> float:
        positions = [idx for idx, value in enumerate(history) if value == number]
        if len(positions) < 3:
            return 0.0
        gaps = [b - a for a, b in zip(positions, positions[1:])]
        closest = min(abs(current_gap - gap) for gap in gaps)
        return max(0.0, 1.0 - closest / max(max(gaps), current_gap, 1))

    def _random_baseline(self, predictions: int, group_size: int, simulations: int) -> list[float]:
        return [
            sum(1 for _ in range(predictions) if self.random.randrange(37) < group_size) / predictions
            for _ in range(simulations)
        ]

    def _loss_streak_stats(self, flags: list[int]) -> dict[str, Any]:
        streaks = []
        current = 0
        for flag in flags:
            if flag:
                streaks.append(current)
                current = 0
            else:
                current += 1
        streaks.append(current)
        ordered = sorted(streaks)
        p95_idx = min(len(ordered) - 1, int(math.ceil(0.95 * len(ordered))) - 1)
        distribution = dict(Counter(streaks))
        return {
            "max_losing_streak": max(streaks) if streaks else 0,
            "average_losing_streak": round(mean(streaks), 4) if streaks else 0,
            "median_losing_streak": median(streaks) if streaks else 0,
            "95th_percentile_losing_streak": ordered[p95_idx] if ordered else 0,
            "loss_streak_distribution": distribution,
        }

    def _quick_hit_rate(self, outcomes: list[int], warmup: int, size: int) -> float:
        hits = total = 0
        for idx in range(warmup, len(outcomes)):
            prediction = self.predict(outcomes[:idx])
            hits += int(outcomes[idx] in [d.number for d in prediction.top(size)])
            total += 1
        return hits / total if total else 0

    def _latest_summary(self, number: int) -> dict[str, Any]:
        return {
            "number": number,
            "colour": colour_of(number),
            "odd_even": odd_even_of(number),
            "low_high": low_high_of(number),
            "dozen": dozen_of(number),
            "column": column_of(number),
            "sectors": sectors_of(number),
            "arcs": arcs_of(number, self.arcs),
        }

    @staticmethod
    def _explain(detail: ScoreDetail) -> dict[str, Any]:
        return {
            "final_score": detail.final_score,
            "component_scores": detail.components,
            "why_selected": detail.supports or ["ranked by combined normalized evidence layers"],
            "contradiction_warnings": detail.warnings,
        }
