import pytest

from roulette_engine.engine import RouletteEngine
from roulette_engine.input import parse_live_csv_records, parse_outcomes
from roulette_engine.live_analysis import loss_streak_stats, prediction_history, source_aware_csv_profile


def test_csv_uses_only_number_column_and_latest_row_is_latest():
    raw = "spin,number,ignored\n1,17,x\n2,,x\n3,34,y\n4,6,z\n"
    assert parse_outcomes(raw) == [17, 34, 6]


def test_can_reverse_when_latest_row_not_latest():
    raw = "number\n6\n34\n17\n"
    assert parse_outcomes(raw, latest_row_is_latest=False) == [17, 34, 6]


def test_invalid_values_raise_validation_error():
    with pytest.raises(ValueError):
        parse_outcomes("1,2,37")


def test_live_csv_removes_done_reverses_and_groups_sessions(tmp_path):
    csv_path = tmp_path / "live.csv"
    csv_path.write_text(
        "table_id,number,color,settled_at,source,boost_multiplier\n"
        "EVO_LIGHTNING,3,RED,2026-05-24 10:21:00+00:00,recent_spin,\n"
        "Done,Done,Done,2026-05-24T10:20:30+00:00,Done,Done\n"
        "EVO_LIGHTNING,2,BLACK,2026-05-24 10:20:00+00:00,recent_spin,\n"
        "EVO_LIGHTNING,1,RED,2026-05-24 10:00:00+00:00,recent_spin,\n",
        encoding="utf-8",
    )
    records = parse_live_csv_records(csv_path, top_row_is_latest=True, session_gap_minutes=10)
    assert [record.number for record in records] == [1, 2, 3]
    assert [record.session_id for record in records] == [0, 1, 1]


def test_live_csv_keeps_backfilled_rows_with_same_number_and_timestamp(tmp_path):
    csv_path = tmp_path / "live.csv"
    csv_path.write_text(
        "table_id,number,color,settled_at,source,boost_multiplier\n"
        "EVO_LIGHTNING,7,RED,2026-05-24 10:21:00+00:00,recent_spin,\n"
        "EVO_LIGHTNING,7,RED,2026-05-24 10:21:00+00:00,recent_spin,\n"
        "EVO_LIGHTNING,8,BLACK,2026-05-24 10:20:00+00:00,recent_spin,\n",
        encoding="utf-8",
    )
    records = parse_live_csv_records(csv_path, top_row_is_latest=True)
    assert [record.number for record in records] == [8, 7, 7]


def test_source_profile_treats_backfill_timestamp_repeats_as_snapshot_blocks(tmp_path):
    csv_path = tmp_path / "live.csv"
    csv_path.write_text(
        "table_id,number,color,settled_at,source,boost_multiplier\n"
        "EVO_LIGHTNING,9,RED,2026-05-24 10:23:00+00:00,recent_spin,\n"
        "Done,Done,Done,2026-05-24T10:22:30+00:00,Done,Done\n"
        "EVO_LIGHTNING,7,RED,2026-05-24 10:21:00+00:00,back_fill,\n"
        "EVO_LIGHTNING,7,RED,2026-05-24 10:21:00+00:00,back_fill,\n"
        "EVO_LIGHTNING,8,BLACK,2026-05-24 10:21:00+00:00,back_fill,\n",
        encoding="utf-8",
    )

    profile = source_aware_csv_profile(csv_path)

    assert profile["valid_number_rows"] == 4
    assert profile["done_marker_rows"] == 1
    assert profile["source_counts"] == {"back_fill": 3, "recent_spin": 1}
    assert profile["backfill_snapshot_blocks"]["count"] == 1
    assert profile["backfill_snapshot_blocks"]["rows"] == 3
    assert profile["backfill_snapshot_blocks"]["block_size_counts"] == {3: 1}


def test_backtest_uses_only_previous_data(monkeypatch):
    outcomes = ([0, 32, 15, 19, 4, 21, 2, 25, 17, 34] * 8)[:70]
    engine = RouletteEngine()
    seen_histories = []
    original_predict = engine.predict

    def spy(history, layer_weights=None):
        seen_histories.append(list(history))
        return original_predict(history, layer_weights)

    monkeypatch.setattr(engine, "predict", spy)
    engine.backtest(outcomes, warmup=30, random_simulations=5)
    assert seen_histories
    for offset, history in enumerate(seen_histories[:40]):
        expected_index = 30 + offset
        assert history == outcomes[:expected_index]
        assert len(history) == expected_index


def test_prediction_history_limit_uses_latest_n():
    assert prediction_history([1, 2, 3, 4, 5], 3) == [3, 4, 5]


def test_prediction_history_zero_uses_all_available_history():
    assert prediction_history([1, 2, 3, 4, 5], 0) == [1, 2, 3, 4, 5]


def test_prediction_history_rejects_negative_limit():
    with pytest.raises(ValueError):
        prediction_history([1, 2, 3], -1)


def test_loss_streak_stats_counts_gaps_and_current_open_streak():
    stats = loss_streak_stats([1, 0, 0, 1, 0, 1, 0, 0, 0])

    assert stats["max_loss_between_two_wins"] == 3
    assert stats["current_losing_streak"] == 3
    assert stats["loss_streak_distribution"] == {0: 1, 1: 1, 2: 1, 3: 1}
