"""Dynamic Roulette State Scoring Engine."""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from statistics import mean, median
from typing import Any, Iterable, Sequence

from .metadata import (
    DEFAULT_ARC_DEFINITIONS,
    SAFETY_NOTE,
    WHEEL_ORDER,
    arcs_of,
    build_arcs,
    colour_of,
    column_of,
    dozen_of,
    expected_probability,
    low_high_of,
    odd_even_of,
    sectors_of,
    street_of,
    value_for_factor,
    validate_number,
    wheel_distance,
    wheel_neighbours,
)
from .patterns import PATTERN_FACTORS, Pattern, detect_patterns_for_window, factor_sequence


WINDOWS = [3, 4, 5, 10, 15, 25, 50]
BACKTEST_GROUP_SIZES = [5, 8, 10, 12, 15, 18]
LAYER_NAMES = ["pattern", "similar_state", "factor_pressure", "wheel_sector_arc", "hot_gap", "transition"]


@dataclass
class RouletteConfig:
    warmup: int = 50
    pattern_min_sample: int = 3
    pattern_min_confidence: float = 0.005
    similarity_threshold: float = 0.65
    performance_window: int = 50
    latest_row_is_latest: bool = True
    random_seed: int = 7
    random_simulations: int = 1000
    arc_definitions: dict[str, tuple[int, int]] = field(default_factory=lambda: dict(DEFAULT_ARC_DEFINITIONS))


@dataclass
class LayerScores:
    factor_pressure: dict[int, float]
    pattern: dict[int, float]
    wheel_sector_arc: dict[int, float]
    hot_gap: dict[int, float]
    similar_state: dict[int, float]
    transition: dict[int, float]
    contradiction_penalty: dict[int, float]
    reasons: dict[int, list[str]]


def parse_outcomes(text: str, latest_row_is_latest: bool = True) -> list[int]:
    """Parse pasted values or CSV text. CSV input uses only the number column when present."""
    if not text.strip():
        return []
    stream = io.StringIO(text.strip())
    sample = text[:1024]
    outcomes: list[int] = []

    try:
        dialect = csv.Sniffer().sniff(sample)
    except csv.Error:
        dialect = csv.excel

    stream.seek(0)
    has_header = False
    try:
        has_header = csv.Sniffer().has_header(sample)
    except csv.Error:
        has_header = "number" in text.splitlines()[0].lower()

    if has_header:
        stream.seek(0)
        reader = csv.DictReader(stream, dialect=dialect)
        if not reader.fieldnames or "number" not in [name.strip() for name in reader.fieldnames if name]:
            raise ValueError("CSV input must include a 'number' column.")
        number_field = next(name for name in reader.fieldnames if name and name.strip() == "number")
        raw_values = [row.get(number_field, "") for row in reader]
    else:
        stream.seek(0)
        reader = csv.reader(stream, dialect=dialect)
        raw_values = [cell for row in reader for cell in row]

    for raw in raw_values:
        value = "" if raw is None else str(raw).strip()
        if value == "":
            continue
        try:
            number = int(value)
        except ValueError as exc:
            raise ValueError(f"Invalid roulette value {value!r}; expected integer 0 to 36.") from exc
        validate_number(number)
        outcomes.append(number)

    if not latest_row_is_latest:
        outcomes.reverse()
    return outcomes


def normalise(scores: dict[int, float]) -> dict[int, float]:
    if not scores:
        return {number: 0.0 for number in range(37)}
    values = [scores.get(number, 0.0) for number in range(37)]
    low = min(values)
    high = max(values)
    if math.isclose(high, low):
        return {number: 0.0 for number in range(37)}
    return {number: (scores.get(number, 0.0) - low) / (high - low) for number in range(37)}


def loss_streaks(hits: Sequence[bool]) -> list[int]:
    streaks: list[int] = []
    current = 0
    for hit in hits:
        if hit:
            streaks.append(current)
            current = 0
        else:
            current += 1
    if current:
        streaks.append(current)
    return streaks


def percentile(values: Sequence[float], pct: float) -> float:
    if not values:
        return 0.0
    sorted_values = sorted(values)
    index = min(len(sorted_values) - 1, max(0, math.ceil((pct / 100) * len(sorted_values)) - 1))
    return sorted_values[index]


def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def sequence_match(a: Sequence[Any], b: Sequence[Any]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    return sum(1 for x, y in zip(a, b) if x == y) / len(a)


class RouletteEngine:
    def __init__(self, config: RouletteConfig | None = None):
        self.config = config or RouletteConfig()
        self.arcs = build_arcs(self.config.arc_definitions)
        self.base_weights = {
            "factor_pressure": 0.18,
            "pattern": 0.25,
            "wheel_sector_arc": 0.15,
            "hot_gap": 0.12,
            "similar_state": 0.20,
            "transition": 0.10,
        }
        self.layer_hits: dict[str, list[bool]] = {name: [] for name in LAYER_NAMES}

    def validation_report(self, outcomes: Sequence[int]) -> dict[str, Any]:
        for number in outcomes:
            validate_number(number)
        return {
            "valid": True,
            "count": len(outcomes),
            "minimum": min(outcomes) if outcomes else None,
            "maximum": max(outcomes) if outcomes else None,
            "safety_note": SAFETY_NOTE,
        }

    def arc_pressure(self, history: Sequence[int], window: int = 25) -> list[dict[str, Any]]:
        recent = list(history[-window:]) if history else []
        rows = []
        for name, numbers in self.arcs.items():
            hits = sum(1 for number in recent if number in numbers)
            expected = len(numbers) / 37
            recent_probability = hits / len(recent) if recent else 0.0
            rows.append(
                {
                    "arc": name,
                    "numbers": numbers,
                    "expected_probability": expected,
                    "recent_frequency": recent_probability,
                    "pressure": recent_probability - expected,
                    "pressure_ratio": recent_probability / expected if expected else 0.0,
                }
            )
        return rows

    def pressure_dashboard(self, history: Sequence[int], window: int = 25) -> list[dict[str, Any]]:
        recent = list(history[-window:]) if history else []
        rows: list[dict[str, Any]] = []
        factors = ["colour", "odd_even", "low_high", "dozen", "column", "street", "sector", "arc"]
        for factor in factors:
            counts: Counter[str] = Counter()
            for number in recent:
                value = value_for_factor(number, factor, self.arcs)
                if isinstance(value, tuple):
                    counts.update(value)
                elif value is not None:
                    counts[value] += 1
            for value, count in counts.most_common():
                expected = expected_probability(factor, value, self.arcs)
                recent_probability = count / len(recent) if recent else 0.0
                rows.append(
                    {
                        "factor": factor,
                        "value": value,
                        "recent_probability": recent_probability,
                        "expected_probability": expected,
                        "pressure": recent_probability - expected,
                        "pressure_ratio": recent_probability / expected if expected else 0.0,
                    }
                )
        return sorted(rows, key=lambda row: row["pressure"], reverse=True)

    def factor_pressure_scores(self, history: Sequence[int]) -> tuple[dict[int, float], dict[int, float], dict[int, list[str]]]:
        scores = {number: 0.0 for number in range(37)}
        penalties = {number: 0.0 for number in range(37)}
        reasons: dict[int, list[str]] = defaultdict(list)
        factors = ["colour", "odd_even", "low_high", "dozen", "column", "street", "sector", "arc"]
        for window in WINDOWS + [len(history)]:
            if window <= 0 or not history:
                continue
            recent = list(history[-window:])
            if not recent:
                continue
            for factor in factors:
                counts: Counter[str] = Counter()
                for outcome in recent:
                    value = value_for_factor(outcome, factor, self.arcs)
                    if isinstance(value, tuple):
                        counts.update(value)
                    elif value is not None:
                        counts[value] += 1
                for value, count in counts.items():
                    expected = expected_probability(factor, value, self.arcs)
                    recent_probability = count / len(recent)
                    pressure = recent_probability - expected
                    if pressure <= 0:
                        continue
                    for number in range(37):
                        number_value = value_for_factor(number, factor, self.arcs)
                        matches = value in number_value if isinstance(number_value, tuple) else number_value == value
                        if matches:
                            scores[number] += pressure * (1 + min(2.0, recent_probability / expected if expected else 0.0))
                            if pressure > 0.05:
                                reasons[number].append(f"{factor} pressure supports {value}")
                        else:
                            penalties[number] += min(0.03, pressure * 0.05)
        return normalise(scores), penalties, reasons

    def pattern_scores(self, history: Sequence[int]) -> tuple[dict[int, float], dict[int, list[str]], list[dict[str, Any]]]:
        scores = {number: 0.0 for number in range(37)}
        reasons: dict[int, list[str]] = defaultdict(list)
        active_patterns = detect_patterns_for_window(history, self.arcs)
        dashboard: list[dict[str, Any]] = []
        if len(history) < 6:
            return scores, reasons, dashboard

        for pattern in active_patterns:
            next_counts: Counter[int] = Counter()
            for end in range(pattern.length, len(history)):
                window = history[end - pattern.length : end]
                historical = detect_patterns_for_window(window, self.arcs)
                if any(candidate.key == pattern.key for candidate in historical):
                    next_counts[history[end]] += 1
            sample_size = sum(next_counts.values())
            if sample_size < self.config.pattern_min_sample:
                continue
            best_probability = 0.0
            for number, count in next_counts.items():
                probability = count / sample_size
                edge = probability - (1 / 37)
                recency_weight = 1.0
                sample_weight = min(1.0, sample_size / 20)
                confidence = sample_weight * edge * recency_weight
                if edge > 0 and confidence > self.config.pattern_min_confidence:
                    scores[number] += confidence
                    reasons[number].append(f"{pattern.pattern_type} on {pattern.factor} previously led to {number}")
                    best_probability = max(best_probability, probability)
            dashboard.append(
                {
                    "factor": pattern.factor,
                    "pattern": pattern.pattern_type,
                    "length": pattern.length,
                    "values": list(pattern.values),
                    "sample_size": sample_size,
                    "next_distribution": dict(next_counts),
                    "best_next_probability": best_probability,
                }
            )
        return normalise(scores), reasons, dashboard

    def hot_gap_scores(self, history: Sequence[int]) -> tuple[dict[int, float], dict[int, list[str]]]:
        scores = {number: 0.0 for number in range(37)}
        reasons: dict[int, list[str]] = defaultdict(list)
        if not history:
            return scores, reasons
        recent = history[-25:]
        total = len(history)
        all_counts = Counter(history)
        recent_counts = Counter(recent)
        for number in range(37):
            recent_freq = recent_counts[number] / len(recent) if recent else 0.0
            all_freq = all_counts[number] / total
            positions = [idx for idx, value in enumerate(history) if value == number]
            current_gap = total - positions[-1] if positions else total
            return_gaps = [b - a for a, b in zip(positions, positions[1:])]
            average_gap = mean(return_gaps) if return_gaps else 37.0
            gap_ratio = current_gap / average_gap if average_gap else 0.0
            rhythm = 0.0
            if return_gaps:
                rhythm = max(0.0, 1.0 - abs(current_gap - average_gap) / max(average_gap, 1.0))
            score = recent_freq * 0.45 + all_freq * 0.25 + min(gap_ratio, 2.0) * 0.10 + rhythm * 0.20
            scores[number] = score
            if recent_freq > (1 / 37):
                reasons[number].append("recent frequency is above baseline")
            if rhythm > 0.5:
                reasons[number].append("gap rhythm is close to prior return gaps")
        return normalise(scores), reasons

    def wheel_sector_arc_scores(self, history: Sequence[int]) -> tuple[dict[int, float], dict[int, list[str]]]:
        scores = {number: 0.0 for number in range(37)}
        reasons: dict[int, list[str]] = defaultdict(list)
        if not history:
            return scores, reasons
        latest = history[-1]
        for radius in range(1, 6):
            for number in wheel_neighbours(latest, radius):
                scores[number] += (6 - radius) / 10
                reasons[number].append(f"wheel neighbour within +/-{radius} of latest {latest}")
        distances = [wheel_distance(a, b) for a, b in zip(history[-11:-1], history[-10:])]
        if distances:
            common_distance, _ = Counter(distances).most_common(1)[0]
            for number in range(37):
                if abs(wheel_distance(latest, number) - common_distance) <= 1:
                    scores[number] += 0.35
                    reasons[number].append("matches recent wheel distance band")
        for row in self.arc_pressure(history, 25):
            if row["pressure"] > 0:
                for number in row["numbers"]:
                    scores[number] += row["pressure"]
                    reasons[number].append(f"active arc support from {row['arc']}")
        for sector_name in ("voisins", "tiers", "orphelins", "zero_spiel"):
            sector_hits = sum(1 for number in history[-25:] if sector_name in sectors_of(number))
            expected = expected_probability("sector", sector_name, self.arcs)
            recent_probability = sector_hits / min(25, len(history))
            pressure = recent_probability - expected
            if pressure > 0:
                for number in range(37):
                    if sector_name in sectors_of(number):
                        scores[number] += pressure
                        reasons[number].append(f"active sector support from {sector_name}")
        return normalise(scores), reasons

    def transition_scores(self, history: Sequence[int]) -> tuple[dict[int, float], dict[int, list[str]]]:
        scores = {number: 0.0 for number in range(37)}
        reasons: dict[int, list[str]] = defaultdict(list)
        if len(history) < 5:
            return scores, reasons
        factors = ["dozen", "column", "street", "colour", "odd_even", "sector", "arc"]
        for factor in factors:
            transitions: dict[str, Counter[str]] = defaultdict(Counter)
            for a, b in zip(history[:-1], history[1:]):
                source = value_for_factor(a, factor, self.arcs)
                target = value_for_factor(b, factor, self.arcs)
                source_values = source if isinstance(source, tuple) else (source,)
                target_values = target if isinstance(target, tuple) else (target,)
                for src in source_values:
                    if src is None:
                        continue
                    for tgt in target_values:
                        if tgt is not None:
                            transitions[src][tgt] += 1
            current = value_for_factor(history[-1], factor, self.arcs)
            current_values = current if isinstance(current, tuple) else (current,)
            for current_value in current_values:
                if current_value is None or current_value not in transitions:
                    continue
                total = sum(transitions[current_value].values())
                for next_value, count in transitions[current_value].items():
                    probability = count / total
                    expected = expected_probability(factor, next_value, self.arcs)
                    edge = probability - expected
                    if edge <= 0:
                        continue
                    for number in range(37):
                        number_value = value_for_factor(number, factor, self.arcs)
                        matches = next_value in number_value if isinstance(number_value, tuple) else number_value == next_value
                        if matches:
                            scores[number] += edge
                            reasons[number].append(f"{factor} transition supports {next_value}")
        return normalise(scores), reasons

    def fingerprint(self, window: Sequence[int]) -> dict[str, Any]:
        counts = Counter(window)
        freq = [counts[number] / len(window) for number in range(37)]
        return {
            "frequency": freq,
            "colour": factor_sequence(window, "colour", self.arcs),
            "odd_even": factor_sequence(window, "odd_even", self.arcs),
            "low_high": factor_sequence(window, "low_high", self.arcs),
            "dozen": factor_sequence(window, "dozen", self.arcs),
            "column": factor_sequence(window, "column", self.arcs),
            "street": factor_sequence(window, "street", self.arcs),
            "sector": factor_sequence(window, "sector", self.arcs),
            "arc": factor_sequence(window, "arc", self.arcs),
            "wheel_distance": [wheel_distance(a, b) for a, b in zip(window[:-1], window[1:])],
            "gap_rhythm": [len(window) - max((idx for idx, value in enumerate(window) if value == number), default=-1) for number in range(37)],
        }

    def fingerprint_similarity(self, a: dict[str, Any], b: dict[str, Any]) -> float:
        parts = [
            cosine_similarity(a["frequency"], b["frequency"]) * 0.25,
            sequence_match(a["colour"], b["colour"]) * 0.08,
            sequence_match(a["odd_even"], b["odd_even"]) * 0.08,
            sequence_match(a["low_high"], b["low_high"]) * 0.06,
            sequence_match(a["dozen"], b["dozen"]) * 0.08,
            sequence_match(a["column"], b["column"]) * 0.08,
            sequence_match(a["street"], b["street"]) * 0.07,
            sequence_match(a["sector"], b["sector"]) * 0.10,
            sequence_match(a["arc"], b["arc"]) * 0.10,
            cosine_similarity(a["wheel_distance"], b["wheel_distance"]) * 0.05,
            cosine_similarity(a["gap_rhythm"], b["gap_rhythm"]) * 0.05,
        ]
        return sum(parts)

    def similar_state_scores(self, history: Sequence[int]) -> tuple[dict[int, float], dict[int, list[str]], list[dict[str, Any]]]:
        scores = {number: 0.0 for number in range(37)}
        reasons: dict[int, list[str]] = defaultdict(list)
        matches: list[dict[str, Any]] = []
        length = 25
        if len(history) < length * 2 + 1:
            return scores, reasons, matches
        current_fp = self.fingerprint(history[-length:])
        for start in range(0, len(history) - length):
            end = start + length
            if end >= len(history):
                continue
            candidate_fp = self.fingerprint(history[start:end])
            similarity = self.fingerprint_similarity(current_fp, candidate_fp)
            if similarity >= self.config.similarity_threshold:
                next_number = history[end]
                matches.append({"start": start, "end": end, "similarity": similarity, "next_number": next_number})
                scores[next_number] += similarity
                reasons[next_number].append(f"appeared after similar 25-spin state ({similarity:.2f})")
                for sector in sectors_of(next_number):
                    for number in range(37):
                        if sector in sectors_of(number):
                            scores[number] += similarity * 0.10
                for arc in arcs_of(next_number, self.arcs):
                    for number in self.arcs[arc]:
                        scores[number] += similarity * 0.10
                next_dozen = dozen_of(next_number)
                if next_dozen:
                    for number in range(37):
                        if dozen_of(number) == next_dozen:
                            scores[number] += similarity * 0.08
                for number in wheel_neighbours(next_number, 2):
                    scores[number] += similarity * 0.08
        return normalise(scores), reasons, matches

    def adaptive_weights(self) -> dict[str, float]:
        weights = dict(self.base_weights)
        for layer, hits in self.layer_hits.items():
            recent = hits[-self.config.performance_window :]
            if not recent:
                continue
            hit_rate = sum(recent) / len(recent)
            baseline = 8 / 37
            if hit_rate > baseline:
                weights[layer] *= 1.10
            else:
                weights[layer] *= 0.90
        weights = {layer: min(0.35, max(0.05, value)) for layer, value in weights.items()}
        total = sum(weights.values())
        return {layer: value / total for layer, value in weights.items()}

    def layer_scores(self, history: Sequence[int]) -> tuple[LayerScores, dict[str, Any]]:
        factor, penalties, factor_reasons = self.factor_pressure_scores(history)
        pattern, pattern_reasons, active_patterns = self.pattern_scores(history)
        wheel, wheel_reasons = self.wheel_sector_arc_scores(history)
        hot_gap, hot_gap_reasons = self.hot_gap_scores(history)
        similar, similar_reasons, similar_matches = self.similar_state_scores(history)
        transition, transition_reasons = self.transition_scores(history)
        reasons: dict[int, list[str]] = defaultdict(list)
        for reason_map in (factor_reasons, pattern_reasons, wheel_reasons, hot_gap_reasons, similar_reasons, transition_reasons):
            for number, items in reason_map.items():
                reasons[number].extend(items)
        return (
            LayerScores(
                factor_pressure=factor,
                pattern=pattern,
                wheel_sector_arc=wheel,
                hot_gap=hot_gap,
                similar_state=similar,
                transition=transition,
                contradiction_penalty=penalties,
                reasons=reasons,
            ),
            {"active_patterns": active_patterns, "similar_matches": similar_matches},
        )

    def score(self, history: Sequence[int]) -> dict[str, Any]:
        for number in history:
            validate_number(number)
        layer_scores, details = self.layer_scores(history)
        weights = self.adaptive_weights()
        final_scores: dict[int, float] = {}
        for number in range(37):
            score = (
                weights["factor_pressure"] * layer_scores.factor_pressure[number]
                + weights["pattern"] * layer_scores.pattern[number]
                + weights["wheel_sector_arc"] * layer_scores.wheel_sector_arc[number]
                + weights["hot_gap"] * layer_scores.hot_gap[number]
                + weights["similar_state"] * layer_scores.similar_state[number]
                + weights["transition"] * layer_scores.transition[number]
                - layer_scores.contradiction_penalty[number]
            )
            final_scores[number] = max(0.0, score)
        final_scores = normalise(final_scores)
        candidate_explanations = {
            number: {
                "final_score": final_scores[number],
                "factor_pressure": layer_scores.factor_pressure[number],
                "pattern": layer_scores.pattern[number],
                "wheel_sector_arc": layer_scores.wheel_sector_arc[number],
                "hot_gap": layer_scores.hot_gap[number],
                "similar_state": layer_scores.similar_state[number],
                "transition": layer_scores.transition[number],
                "contradiction_penalty": layer_scores.contradiction_penalty[number],
                "reasons": layer_scores.reasons.get(number, [])[:12],
                "contradiction_warnings": ["contradicts one or more high-pressure factors"]
                if layer_scores.contradiction_penalty[number] > 0
                else [],
            }
            for number in range(37)
        }
        return {
            "scores": final_scores,
            "weights": weights,
            "candidate_explanations": candidate_explanations,
            **details,
        }

    def top_numbers(self, history: Sequence[int], n: int) -> list[int]:
        scored = self.score(history)["scores"]
        return [number for number, _ in sorted(scored.items(), key=lambda item: item[1], reverse=True)[:n]]

    def update_layer_performance(self, history: Sequence[int], actual: int, group_size: int = 8) -> None:
        layer_scores, _ = self.layer_scores(history)
        for layer in LAYER_NAMES:
            scores = getattr(layer_scores, layer)
            top = [number for number, _ in sorted(scores.items(), key=lambda item: item[1], reverse=True)[:group_size]]
            self.layer_hits[layer].append(actual in top)

    def backtest(self, outcomes: Sequence[int], group_sizes: Sequence[int] = BACKTEST_GROUP_SIZES) -> dict[str, Any]:
        for number in outcomes:
            validate_number(number)
        results: dict[int, dict[str, Any]] = {}
        predictions_by_size: dict[int, list[bool]] = {size: [] for size in group_sizes}
        self.layer_hits = {name: [] for name in LAYER_NAMES}
        for index in range(min(self.config.warmup, len(outcomes)), len(outcomes)):
            history = outcomes[:index]
            actual = outcomes[index]
            scored = self.score(history)["scores"]
            ranked = [number for number, _ in sorted(scored.items(), key=lambda item: item[1], reverse=True)]
            for size in group_sizes:
                predictions_by_size[size].append(actual in ranked[:size])
            self.update_layer_performance(history, actual)

        for size, hits_list in predictions_by_size.items():
            bets = len(hits_list)
            hits = sum(hits_list)
            misses = bets - hits
            baseline = size / 37
            expected_hits = bets * baseline
            stake = size * bets
            returns = 36 * hits
            streaks = loss_streaks(hits_list)
            results[size] = {
                "bets": bets,
                "hits": hits,
                "misses": misses,
                "hit_rate": hits / bets if bets else 0.0,
                "theoretical_baseline": baseline,
                "expected_hits": expected_hits,
                "edge_vs_baseline": (hits / bets - baseline) if bets else 0.0,
                "stake": stake,
                "return": returns,
                "profit": returns - stake,
                "roi": ((returns - stake) / stake) if stake else 0.0,
                "max_losing_streak": max(streaks) if streaks else 0,
                "average_losing_streak": mean(streaks) if streaks else 0.0,
                "median_losing_streak": median(streaks) if streaks else 0.0,
                "p95_losing_streak": percentile(streaks, 95),
                "loss_streak_distribution": dict(Counter(streaks)),
            }
        random_baseline = self.random_baseline(len(outcomes) - min(self.config.warmup, len(outcomes)), group_sizes)
        for size, row in results.items():
            random_rates = random_baseline[size]
            row["random_average_hit_rate"] = mean(random_rates) if random_rates else 0.0
            row["algorithm_percentile_vs_random"] = (
                sum(1 for rate in random_rates if rate <= row["hit_rate"]) / len(random_rates) * 100 if random_rates else 0.0
            )
        return {"results": results, "best_group_size": self.best_group_size(results)}

    def random_baseline(self, bets: int, group_sizes: Sequence[int]) -> dict[int, list[float]]:
        rng = random.Random(self.config.random_seed)
        output: dict[int, list[float]] = {size: [] for size in group_sizes}
        for size in group_sizes:
            for _ in range(self.config.random_simulations):
                hits = 0
                for _ in range(bets):
                    actual = rng.randrange(37)
                    picks = set(rng.sample(range(37), size))
                    hits += actual in picks
                output[size].append(hits / bets if bets else 0.0)
        return output

    @staticmethod
    def best_group_size(results: dict[int, dict[str, Any]]) -> int | None:
        if not results:
            return None
        return max(results, key=lambda size: (results[size]["edge_vs_baseline"], results[size]["roi"]))

    def shuffle_test(self, outcomes: Sequence[int]) -> dict[str, Any]:
        shuffled = list(outcomes)
        random.Random(self.config.random_seed).shuffle(shuffled)
        return self.backtest(shuffled)

    def train_test_split_validation(self, outcomes: Sequence[int]) -> dict[str, Any]:
        split = int(len(outcomes) * 0.70)
        validation = outcomes[split:]
        prefix = outcomes[:split]
        combined = list(prefix) + list(validation)
        old_warmup = self.config.warmup
        self.config.warmup = max(old_warmup, split)
        try:
            return self.backtest(combined)
        finally:
            self.config.warmup = old_warmup

    def report(self, outcomes: Sequence[int], include_backtest: bool = True) -> dict[str, Any]:
        score_report = self.score(outcomes) if outcomes else {}
        scores = score_report.get("scores", {})
        ranked = [number for number, _ in sorted(scores.items(), key=lambda item: item[1], reverse=True)]
        backtest_report = self.backtest(outcomes) if include_backtest and outcomes else {}
        return {
            "safety_note": SAFETY_NOTE,
            "metadata_validation": self.validation_report(outcomes),
            "cleaned_outcome_count": len(outcomes),
            "latest_outcome_summary": {
                "latest_number": outcomes[-1] if outcomes else None,
                "colour": colour_of(outcomes[-1]) if outcomes else None,
                "dozen": dozen_of(outcomes[-1]) if outcomes else None,
                "column": column_of(outcomes[-1]) if outcomes else None,
                "sector": sectors_of(outcomes[-1]) if outcomes else (),
                "arc": arcs_of(outcomes[-1], self.arcs) if outcomes else (),
            },
            "current_factor_pressure_dashboard": self.pressure_dashboard(outcomes),
            "current_active_pattern_dashboard": score_report.get("active_patterns", []),
            "current_arc_sector_pressure": {
                "arcs": self.arc_pressure(outcomes),
                "sectors": [row for row in self.pressure_dashboard(outcomes) if row["factor"] == "sector"],
            },
            "strategy_backtest_table": backtest_report.get("results", {}),
            "best_group_size": backtest_report.get("best_group_size"),
            "top_5_candidate_numbers": ranked[:5],
            "top_8_candidate_numbers": ranked[:8],
            "top_12_candidate_numbers": ranked[:12],
            "candidate_explanations": {number: score_report.get("candidate_explanations", {}).get(number) for number in ranked[:12]},
            "anti_overfitting_guidance": {
                "random_baseline_included": include_backtest,
                "shuffle_test_available": True,
                "train_test_split_available": True,
                "interpretation": "If random simulation performs the same as algorithm, no statistical edge is demonstrated.",
            },
        }


def report_to_json(report: dict[str, Any]) -> str:
    def default(value: Any) -> Any:
        if isinstance(value, Pattern):
            return {"factor": value.factor, "pattern_type": value.pattern_type, "length": value.length, "values": value.values}
        if isinstance(value, tuple):
            return list(value)
        return str(value)

    return json.dumps(report, indent=2, sort_keys=True, default=default)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Dynamic Roulette State Scoring Engine")
    parser.add_argument("--file", help="Path to CSV or pasted-list text file.")
    parser.add_argument("--data", help="Inline CSV or pasted list.")
    parser.add_argument("--no-backtest", action="store_true", help="Skip walk-forward backtest.")
    parser.add_argument("--warmup", type=int, default=50, help="Walk-forward warmup size.")
    parser.add_argument("--latest-first", action="store_true", help="Input rows are newest first; reverse internally.")
    return parser


def load_cli_outcomes(args: argparse.Namespace) -> list[int]:
    if args.file:
        with open(args.file, "r", encoding="utf-8") as handle:
            text = handle.read()
    elif args.data:
        text = args.data
    else:
        raise SystemExit("Provide --file or --data.")
    return parse_outcomes(text, latest_row_is_latest=not args.latest_first)


def run_cli(argv: Sequence[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    config = RouletteConfig(warmup=args.warmup, latest_row_is_latest=not args.latest_first)
    engine = RouletteEngine(config)
    outcomes = load_cli_outcomes(args)
    print(report_to_json(engine.report(outcomes, include_backtest=not args.no_backtest)))
    return 0
