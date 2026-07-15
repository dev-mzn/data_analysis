import json

from roulette_ml.cli import _display_latest_numbers, _find_anchor_index, _load_outcomes, optimize_strategy
from roulette_ml.config import config_from_dict
from roulette_ml.model import train_best_model
from roulette_ml.session import RouletteMLLiveSession


SAMPLE = ([0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30] * 8)


def test_config_from_dict_loads_candidate_windows():
    config = config_from_dict(
        {
            "data_file": "outcomes.csv",
            "candidate_windows": [5, 10],
            "auto_optimize": True,
            "optimize_top_n": [5, 8],
            "optimizer_model_sets": [["adaptive_recent"], ["markov_transition"]],
        }
    )

    assert config.data_file == "outcomes.csv"
    assert config.candidate_windows == (5, 10)
    assert config.auto_optimize is True
    assert config.optimize_top_n == (5, 8)
    assert config.optimizer_model_sets == (("adaptive_recent",), ("markov_transition",))


def test_live_csv_config_loads_latest_feed_in_chronological_order(tmp_path):
    csv_path = tmp_path / "live.csv"
    csv_path.write_text(
        "table_id,number,color,settled_at,source,boost_multiplier\n"
        "EVO_LIGHTNING,3,RED,2026-05-24 10:21:00+00:00,recent_spin,\n"
        "Done,Done,Done,2026-05-24T10:20:30+00:00,Done,Done\n"
        "EVO_LIGHTNING,2,BLACK,2026-05-24 10:20:00+00:00,recent_spin,\n"
        "EVO_LIGHTNING,1,RED,2026-05-24 10:00:00+00:00,recent_spin,\n",
        encoding="utf-8",
    )
    config = config_from_dict(
        {
            "data_file": str(csv_path),
            "source_format": "live_csv",
            "top_row_is_latest": True,
            "history_limit": 2,
            "candidate_windows": [5, 10],
        }
    )

    assert _load_outcomes(config) == [2, 3]
    full_config = config_from_dict(
        {
            "data_file": str(csv_path),
            "source_format": "live_csv",
            "top_row_is_latest": True,
            "history_limit": 0,
            "candidate_windows": [5, 10],
        }
    )
    outcomes = _load_outcomes(full_config)
    assert outcomes == [1, 2, 3]
    assert _display_latest_numbers(full_config, outcomes) == [3, 2, 1]
    assert _find_anchor_index(outcomes, [3, 2]) == 3


def test_train_best_model_selects_window_and_predicts_top_n():
    model = train_best_model(SAMPLE, candidate_windows=(5, 8, 10), validation_fraction=0.2, top_n=5)

    ranked = model.predict_top(SAMPLE, 5)

    assert model.window in {5, 8, 10}
    assert len(ranked) == 5
    assert all(0 <= item["number"] <= 36 for item in ranked)
    assert model.validation_report["model_type"] == "weighted_ensemble"
    assert model.validation_report["selected_window"] == model.window
    assert {item["name"] for item in model.validation_report["components"]} & {"naive_bayes", "markov_transition"}


def test_live_session_marks_win_or_loss_and_updates_next_candidates():
    model = train_best_model(SAMPLE, candidate_windows=(5, 8), validation_fraction=0.2, top_n=5)
    session = RouletteMLLiveSession(model=model, history=list(SAMPLE), top_n=5)
    start = session.start()
    actual = start["next_candidates"][0]

    response = session.record_spin(actual)

    assert response["result_for_new_spin"]["outcome"] == "win"
    assert response["session_score"]["wins"] == 1
    assert response["session_score"]["max_loss_streak"] == 0
    assert len(response["next_candidates"]) == 5
    json.dumps(response)


def test_optimize_strategy_returns_leaderboard_and_selected_model():
    config = config_from_dict(
        {
            "data_file": "outcomes.csv",
            "candidate_windows": [5],
            "optimize_top_n": [5, 8],
            "optimizer_model_sets": [["adaptive_recent"], ["markov_transition"]],
            "validation_fraction": 0.2,
            "validation_limit": 20,
        }
    )

    model, top_n, report = optimize_strategy(SAMPLE, config)

    assert top_n in {5, 8}
    assert model.validation_report["top_n"] == top_n
    assert report["leaderboard"]
    assert report["selected"] == report["leaderboard"][0]
