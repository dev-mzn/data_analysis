from roulette_engine.metadata import arcs_of, build_arcs, clockwise_arc, colour_of, column_of
from roulette_engine.metadata import sectors_of, wheel_neighbours


def test_column_mapping_required_examples():
    assert column_of(29) == 2
    assert column_of(18) == 3
    assert column_of(7) == 1


def test_colour_mapping_required_examples():
    assert colour_of(32) == "red"
    assert colour_of(26) == "black"
    assert colour_of(0) == "green"


def test_sector_membership_required_examples():
    assert "Orphelins" in sectors_of(17)
    assert "Voisins" in sectors_of(32)
    assert "Zero Spiel" in sectors_of(32)
    assert "Tiers" in sectors_of(30)


def test_wheel_neighbour_radius_two_for_32():
    assert wheel_neighbours(32, 2) == [26, 0, 32, 15, 19]


def test_custom_arc_wrap_around_works():
    assert clockwise_arc(12, 15) == [12, 35, 3, 26, 0, 32, 15]


def test_default_custom_arcs_are_correct():
    arcs = build_arcs()
    assert arcs["Arc A"] == [19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11]
    assert arcs["Arc B"] == [30, 8, 23, 10, 5, 24]
    assert arcs["Arc C"] == [16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28]
    assert arcs["Arc D"] == [12, 35, 3, 26, 0, 32, 15]
    assert "Arc D" in arcs_of(0, arcs)
