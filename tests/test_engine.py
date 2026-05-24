import pytest

from dynamic_roulette.engine import RouletteConfig, RouletteEngine, parse_outcomes


def test_parse_csv_uses_only_number_column():
    text = "spin,number,note\n1,32,a\n2,,blank\n3,26,b\n"
    assert parse_outcomes(text) == [32, 26]


def test_parse_latest_first_reverses_to_oldest_first():
    text = "number\n1\n2\n3\n"
    assert parse_outcomes(text, latest_row_is_latest=False) == [3, 2, 1]


def test_parse_invalid_value_raises_validation_error():
    with pytest.raises(ValueError):
        parse_outcomes("1,2,99")


def test_latest_row_treated_as_latest_when_configured():
    engine = RouletteEngine(RouletteConfig(warmup=3, latest_row_is_latest=True, random_simulations=1))
    outcomes = parse_outcomes("number\n1\n2\n3\n", latest_row_is_latest=engine.config.latest_row_is_latest)
    assert engine.report(outcomes, include_backtest=False)["latest_outcome_summary"]["latest_number"] == 3


def test_backtest_uses_only_previous_data(monkeypatch):
    outcomes = list(range(20)) + [20, 21, 22]
    engine = RouletteEngine(RouletteConfig(warmup=5, random_simulations=1))
    seen_histories = []
    original_score = engine.score

    def spy_score(history):
        seen_histories.append(list(history))
        return original_score(history)

    monkeypatch.setattr(engine, "score", spy_score)
    engine.backtest(outcomes, group_sizes=[5])

    prediction_histories = seen_histories
    assert prediction_histories
    for index, history in enumerate(prediction_histories, start=5):
        assert history == outcomes[:index]
        assert outcomes[index] not in history[index:]


def test_no_future_leakage_actual_not_required_for_prediction(monkeypatch):
    outcomes = [0, 1, 2, 3, 4, 5, 6, 7]
    engine = RouletteEngine(RouletteConfig(warmup=3, random_simulations=1))
    ranked_calls = []

    def fake_score(history):
        ranked_calls.append(list(history))
        return {"scores": {number: float(36 - number) for number in range(37)}}

    monkeypatch.setattr(engine, "score", fake_score)
    engine.backtest(outcomes, group_sizes=[5])
    assert ranked_calls == [outcomes[:3], outcomes[:4], outcomes[:5], outcomes[:6], outcomes[:7]]
