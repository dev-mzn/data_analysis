from roulette_engine.metadata import build_arcs
from roulette_engine.state_analysis import (
    expected_probabilities,
    pressure_dashboard,
    score_state_pressure,
    values_for_number,
)


def test_expected_probabilities_include_sector_arc_and_zero_values():
    arcs = build_arcs()
    expected = expected_probabilities(arcs)
    assert expected["dozen"][1] == 12 / 37
    assert expected["column"][None] == 1 / 37
    assert expected["sector"]["Voisins"] == 17 / 37
    assert expected["arc"]["Arc D"] == 7 / 37


def test_values_for_number_handles_overlapping_sector_and_arc():
    arcs = build_arcs()
    assert set(values_for_number(32, "sector", arcs)) == {"Voisins", "Zero Spiel"}
    assert values_for_number(32, "arc", arcs) == ("Arc D",)


def test_pressure_dashboard_calculates_recent_probability_and_pressure():
    history = [1, 3, 5, 7, 9, 12, 14, 16, 18, 19]
    dashboard = pressure_dashboard(history, build_arcs())
    red = dashboard["10"]["colour"]["red"]
    assert red["count"] == 10
    assert red["recent_probability"] == 1.0
    assert red["pressure"] > 0.5
    assert red["state"] == "hot"


def test_score_state_pressure_returns_scores_notes_and_analysis():
    history = ([1, 3, 5, 7, 9, 2, 4, 6, 8, 10] * 8) + [1, 3, 5, 7, 9]
    scores, notes, dashboard, lookup = score_state_pressure(history, build_arcs(), window=20)
    assert set(scores) == set(range(37))
    assert "20" in dashboard
    assert isinstance(lookup, dict)
    assert any(score >= 0 for score in scores.values())
    assert isinstance(notes, dict)
