from __future__ import annotations

from datetime import date, timedelta

import pytest

from paschalion import GregorianDate, JulianDate


@pytest.mark.parametrize(
    ("julian", "gregorian"),
    [
        ((1, 3, 1), (1, 2, 27)),
        ((325, 4, 18), (325, 4, 19)),
        ((1000, 3, 31), (1000, 4, 6)),
        ((1500, 2, 28), (1500, 3, 9)),
        ((1500, 3, 1), (1500, 3, 11)),
        ((1900, 2, 29), (1900, 3, 13)),
        ((1917, 10, 25), (1917, 11, 7)),
        ((2000, 2, 29), (2000, 3, 13)),
        ((2027, 4, 19), (2027, 5, 2)),
        ((2099, 12, 31), (2100, 1, 13)),
        ((2100, 2, 29), (2100, 3, 14)),
        ((2100, 3, 1), (2100, 3, 15)),
        ((9999, 4, 15), (9999, 6, 27)),
        ((10000, 4, 6), (10000, 6, 18)),
    ],
)
def test_julian_to_gregorian(julian: tuple[int, int, int], gregorian: tuple[int, int, int]) -> None:
    assert JulianDate(*julian).to_gregorian().as_list() == list(gregorian)
    assert GregorianDate(*gregorian).to_julian().as_list() == list(julian)


def test_conversion_agrees_with_datetime() -> None:
    day = date(200, 3, 1)
    while day < date(9996, 12, 31):
        julian = GregorianDate.from_date(day).to_julian()
        assert julian.weekday() == day.weekday()
        assert julian.to_gregorian().as_list() == [day.year, day.month, day.day]
        assert julian.to_date() == day
        assert julian.plus_days(1000).to_date() == day + timedelta(days=1000)
        day += timedelta(days=101)


def test_weekday_agrees_with_datetime() -> None:
    day = date(1, 1, 1)
    while day <= date(400, 12, 31):
        assert GregorianDate.from_date(day).weekday() == day.weekday()
        day += timedelta(days=19)


@pytest.mark.parametrize(
    ("value", "message"),
    [
        ((0, 1, 1), "year"),
        ((2027, 0, 1), "month"),
        ((2027, 13, 1), "month"),
        ((2027, 2, 29), "day"),
        ((2027, 4, 31), "day"),
    ],
)
def test_julian_rejects_impossible_dates(value: tuple[int, int, int], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        JulianDate(*value)


def test_gregorian_keeps_its_own_leap_year_rule() -> None:
    with pytest.raises(ValueError, match="day"):
        GregorianDate(1900, 2, 29)
    assert GregorianDate(2000, 2, 29).as_list() == [2000, 2, 29]


def test_julian_1900_is_a_leap_year() -> None:
    assert JulianDate(1900, 2, 29).as_list() == [1900, 2, 29]


def test_dates_of_different_calendars_are_not_equal() -> None:
    assert JulianDate(2027, 1, 1) == JulianDate(2027, 1, 1)
    assert JulianDate(2027, 1, 1) != GregorianDate(2027, 1, 1)
    assert hash(JulianDate(2027, 1, 1)) == hash(JulianDate(2027, 1, 1))


def test_text_form() -> None:
    assert str(JulianDate(2027, 4, 19)) == "2027-04-19"
    assert JulianDate(2027, 4, 19).as_list() == [2027, 4, 19]


def test_plus_days_crosses_month_and_year_boundaries() -> None:
    assert JulianDate(2027, 2, 28).plus_days(1) == JulianDate(2027, 3, 1)
    assert JulianDate(2028, 2, 28).plus_days(1) == JulianDate(2028, 2, 29)
    assert JulianDate(2027, 12, 31).plus_days(1) == JulianDate(2028, 1, 1)
    assert JulianDate(2027, 1, 1).plus_days(-1) == JulianDate(2026, 12, 31)


@pytest.mark.parametrize("calendar", [JulianDate, GregorianDate])
def test_first_year_and_very_large_years(calendar: type[JulianDate] | type[GregorianDate]) -> None:
    with pytest.raises(ValueError, match="before year 1"):
        calendar(1, 1, 1).plus_days(-1)
    for year in (4, 100, 400, 800, 10**50):
        assert calendar(year, 12, 31).plus_days(1) == calendar(year + 1, 1, 1)
        assert calendar(year + 1, 1, 1).plus_days(-1) == calendar(year, 12, 31)


def test_conversion_boundaries() -> None:
    with pytest.raises(ValueError, match="before year 1"):
        JulianDate(1, 1, 2).to_gregorian()
    assert JulianDate(1, 1, 3).to_gregorian() == GregorianDate(1, 1, 1)
    huge = JulianDate(10**50, 2, 29)
    assert huge.to_gregorian().to_julian() == huge
    with pytest.raises(ValueError, match="9999"):
        huge.to_date()


def test_date_components_are_integers_not_flags() -> None:
    with pytest.raises(ValueError, match="month"):
        GregorianDate(1, True, 1)
    with pytest.raises(ValueError, match="day"):
        JulianDate(1, 1, True)
    with pytest.raises(TypeError, match="integer"):
        JulianDate(2027, 1, 1).plus_days(True)
