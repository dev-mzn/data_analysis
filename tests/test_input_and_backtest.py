import pytest

from roulette_engine.engine import RouletteEngine
from roulette_engine.input import parse_live_csv_records, parse_outcomes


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
