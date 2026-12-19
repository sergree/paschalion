from __future__ import annotations

import pytest

from paschalion import JulianDate, easter, moveable


def test_great_lent_2027() -> None:
    cycle = moveable(2027)
    assert cycle.lent_start == JulianDate(2027, 3, 2)
    assert cycle.lent_start.weekday() == 0
    assert cycle.lent_start.to_gregorian().as_list() == [2027, 3, 15]


def test_offsets_from_pascha() -> None:
    offsets = {
        "triodion_start": -70,
        "meatfare": -56,
        "cheesefare": -49,
        "lent_start": -48,
        "palm_sunday": -7,
        "midfeast": 24,
        "ascension": 39,
        "pentecost": 49,
        "all_saints": 56,
        "apostles_fast_start": 57,
    }
    for year in range(1997, 2529, 13):
        cycle = moveable(year)
        for name, offset in offsets.items():
            assert getattr(cycle, name) == cycle.pascha.plus_days(offset), (year, name)


def test_sundays_are_sundays_and_lent_starts_on_a_monday() -> None:
    sundays = (
        "pascha",
        "triodion_start",
        "meatfare",
        "cheesefare",
        "palm_sunday",
        "pentecost",
        "all_saints",
    )
    for year in range(1, 1100, 6):
        cycle = moveable(year)
        for name in sundays:
            assert getattr(cycle, name).weekday() == 6, (year, name)
        assert cycle.lent_start.weekday() == 0
        assert cycle.apostles_fast_start.weekday() == 0
        assert cycle.midfeast.weekday() == 2
        assert cycle.ascension.weekday() == 3


def test_apostles_fast_ends_on_the_eve_of_the_feast() -> None:
    cycle = moveable(2027)
    assert cycle.apostles_fast_start == JulianDate(2027, 6, 15)
    assert cycle.apostles_fast_end == JulianDate(2027, 6, 28)
    assert cycle.apostles_fast_end.to_gregorian().as_list() == [2027, 7, 11]


def test_apostles_fast_always_ends_on_june_28() -> None:
    for year in range(1, 600):
        assert moveable(year).apostles_fast_end == JulianDate(year, 6, 28), year


def test_known_years_new_style() -> None:
    assert moveable(2026).lent_start.to_gregorian().as_list() == [2026, 2, 23]
    assert moveable(2026).pentecost.to_gregorian().as_list() == [2026, 5, 31]
    assert moveable(2024).lent_start.to_gregorian().as_list() == [2024, 3, 18]
    assert moveable(2024).pentecost.to_gregorian().as_list() == [2024, 6, 23]


def test_moveable_agrees_with_easter() -> None:
    assert moveable(2027).pascha == easter(2027).julian


@pytest.mark.parametrize("year", [0, -5, "2027"])
def test_rejects_bad_years(year: object) -> None:
    with pytest.raises(ValueError, match="positive integer"):
        moveable(year)  # ty: ignore[invalid-argument-type]


def test_to_dict() -> None:
    data = moveable(2027).to_dict()
    assert data["pascha"] == [2027, 4, 19]
    assert data["pentecost"] == [2027, 6, 7]
