from __future__ import annotations

import pytest

from paschalion import KEY_LETTERS, easter


def test_key_letters_cover_march_22_to_april_25() -> None:
    assert len(KEY_LETTERS) == 35
    assert len(set(KEY_LETTERS)) == 35


@pytest.mark.parametrize(
    ("year", "julian", "gregorian"),
    [
        (2024, (2024, 4, 22), (2024, 5, 5)),
        (2025, (2025, 4, 7), (2025, 4, 20)),
        (2033, (2033, 4, 11), (2033, 4, 24)),
    ],
)
def test_well_known_years(year: int, julian: tuple[int, int, int], gregorian: tuple[int, int, int]) -> None:
    pascha = easter(year)
    assert pascha.julian.as_list() == list(julian)
    assert pascha.gregorian.as_list() == list(gregorian)


@pytest.mark.parametrize(
    ("year", "key", "vruceleto", "foundation", "epact"),
    [
        # Three rows of the table printed in the Typikon, see tests/data/SOURCES.md.
        (2026, "З", 2, 23, 28),  # noqa: RUF001
        (2027, "Ъ", 3, 4, 17),
        (2028, "Л", 5, 15, 6),
    ],
)
def test_rows_of_the_printed_table(year: int, key: str, vruceleto: int, foundation: int, epact: int) -> None:
    pascha = easter(year)
    assert (pascha.key, pascha.vruceleto, pascha.foundation, pascha.epact) == (
        key,
        vruceleto,
        foundation,
        epact,
    )


def test_easter_is_always_a_sunday() -> None:
    for year in range(1, 5000):
        assert easter(year).julian.weekday() == 6


def test_easter_stays_between_march_22_and_april_25_old_style() -> None:
    for year in range(1, 533):
        day_of_pascha = easter(year).julian
        month, day = day_of_pascha.month, day_of_pascha.day
        assert (month, day) >= (3, 22)
        assert (month, day) <= (4, 25)


def test_paschalia_repeats_every_532_years() -> None:
    for year in range(1, 533):
        first, again = easter(year), easter(year + 532)
        assert again.julian.as_list()[1:] == first.julian.as_list()[1:]
        assert (again.key, again.vruceleto, again.foundation, again.epact) == (
            first.key,
            first.vruceleto,
            first.foundation,
            first.epact,
        )


def test_works_beyond_year_9999() -> None:
    pascha = easter(10000)
    assert pascha.julian.as_list() == [10000, 4, 6]
    assert pascha.gregorian.as_list() == [10000, 6, 18]
    assert easter(100000).gregorian.as_list() == [100002, 4, 21]


def test_years_before_the_gregorian_reform() -> None:
    assert easter(1000).gregorian.as_list() == [1000, 4, 6]
    assert easter(1).gregorian.as_list() == [1, 3, 25]


def test_to_date_refuses_years_after_9999() -> None:
    assert easter(2027).gregorian.to_date().isoformat() == "2027-05-02"
    with pytest.raises(ValueError, match="9999"):
        easter(10000).gregorian.to_date()


@pytest.mark.parametrize("year", [0, -1, 2027.0, "2027", True, None])
def test_rejects_everything_but_a_positive_integer(year: object) -> None:
    with pytest.raises(ValueError, match="positive integer"):
        easter(year)  # ty: ignore[invalid-argument-type]


def test_to_dict_is_json_ready() -> None:
    data = easter(2027).to_dict()
    assert data["julian"] == [2027, 4, 19]
    assert data["gregorian_iso"] == "2027-05-02"
    assert data["key"] == "Ъ"
