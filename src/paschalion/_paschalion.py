"""Orthodox Pascha and the paschal tables of the Typikon."""

from __future__ import annotations

from dataclasses import dataclass

from ._calendar import GregorianDate, JulianDate, _check_year

YEAR_FROM_ADAM_OFFSET = 5508
"""Offset from the Julian year to the Byzantine year at Pascha."""

KEY_LETTERS = "АБВГДЕЖЅЗИІКЛМНОПРСТУФХѾЦЧШЩЪЫЬѢЮѪѦ"
"""The 35 key letters for 22 March through 25 April in the Julian calendar."""


@dataclass(frozen=True)
class Pascha:
    """The date of Pascha in both calendars and its values in the Typikon.

    ``year`` is the Julian year. The letter in ``key`` identifies the Julian
    date of Pascha, starting with the first letter of ``KEY_LETTERS`` on 22 March.
    """

    year: int
    julian: JulianDate
    gregorian: GregorianDate
    key: str
    vruceleto: int
    foundation: int
    epact: int
    circle_of_sun: int
    circle_of_moon: int

    @property
    def from_adam(self) -> int:
        """Return the Byzantine year at Pascha, counting from the creation of the world."""
        return self.year + YEAR_FROM_ADAM_OFFSET

    def to_dict(self) -> dict[str, int | str | list[int]]:
        """Return the dates and paschal values as a JSON-compatible dictionary.

        Each date appears both as a ``[year, month, day]`` list and as a
        ``YYYY-MM-DD`` string under the corresponding ``_iso`` key.
        """
        return {
            "year": self.year,
            "from_adam": self.from_adam,
            "julian": self.julian.as_list(),
            "gregorian": self.gregorian.as_list(),
            "julian_iso": str(self.julian),
            "gregorian_iso": str(self.gregorian),
            "key": self.key,
            "vruceleto": self.vruceleto,
            "foundation": self.foundation,
            "epact": self.epact,
            "circle_of_sun": self.circle_of_sun,
            "circle_of_moon": self.circle_of_moon,
        }


def easter(year: int) -> Pascha:
    """Calculate Orthodox Pascha for ``year`` using the Alexandrian computus.

    The same rule applies to every year, including those before its adoption.
    Raise ``ValueError`` unless ``year`` is a positive integer.

    >>> from paschalion import easter
    >>> pascha = easter(2027)
    >>> print(pascha.julian, pascha.gregorian)
    2027-04-19 2027-05-02
    """
    _check_year(year)

    # The ecclesiastical full moon is counted from 21 March, Julian.
    moon = (19 * (year % 19) + 15) % 30
    sunday = (2 * (year % 4) + 4 * (year % 7) - moon + 34) % 7
    key_index = moon + sunday
    julian = JulianDate(year, 3, 22).plus_days(key_index)

    circle_of_sun = (year + YEAR_FROM_ADAM_OFFSET - 1) % 28 + 1
    circle_of_moon = (year + YEAR_FROM_ADAM_OFFSET - 1) % 19 + 1

    return Pascha(
        year=year,
        julian=julian,
        gregorian=julian.to_gregorian(),
        key=KEY_LETTERS[key_index],
        vruceleto=(circle_of_sun + circle_of_sun // 4 - 1) % 7 + 1,
        foundation=((11 * (circle_of_moon - 1) + 13) % 30) + 1 + (circle_of_moon >= 17),
        epact=(moon - 5) % 30,
        circle_of_sun=circle_of_sun,
        circle_of_moon=circle_of_moon,
    )
