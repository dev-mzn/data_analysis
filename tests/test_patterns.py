from roulette_engine.metadata import column_of
from roulette_engine.patterns import classify_sequence


def test_required_shape_patterns():
    assert "ABA" in classify_sequence(["a", "b", "a"], [1, 2, 1])
    assert "ABAB" in classify_sequence(["a", "b", "a", "b"], [1, 2, 1, 2])
    assert "AABB" in classify_sequence(["a", "a", "b", "b"], [1, 1, 2, 2])
    assert "AAAB" in classify_sequence(["a", "a", "a", "b"], [1, 1, 1, 2])
    assert "ABBB" in classify_sequence(["a", "b", "b", "b"], [1, 2, 2, 2])
    assert "AAAA" in classify_sequence(["a", "a", "a", "a"], [1, 1, 1, 1])


def test_compression_and_expansion_detection():
    assert "compression" in classify_sequence([7, 7, 7], [7, 7, 7])
    assert "expansion" in classify_sequence([1, 2, 3], [1, 2, 3])


def test_decreasing_delta_pattern_and_not_same_column():
    patterns = classify_sequence([29, 18, 7], [29, 18, 7])
    assert "numeric decreasing" in patterns
    assert "arithmetic delta pattern" in patterns
    assert [column_of(n) for n in [29, 18, 7]] == [2, 3, 1]
