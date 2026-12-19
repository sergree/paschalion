"""The liturgical cycle around Orthodox Pascha."""

from __future__ import annotations

from dataclasses import dataclass, fields

from ._calendar import JulianDate
from ._paschalion import easter


@dataclass(frozen=True)
class Moveable:
    """Julian dates of the feasts and fasts associated with Pascha.

    The Apostles' Fast runs from the Monday after All Saints Sunday
    through 28 June, inclusive.
    """

    year: int
    pascha: JulianDate
    triodion_start: JulianDate
    meatfare: JulianDate
    cheesefare: JulianDate
    lent_start: JulianDate
    palm_sunday: JulianDate
    midfeast: JulianDate
    ascension: JulianDate
    pentecost: JulianDate
    all_saints: JulianDate
    apostles_fast_start: JulianDate
    apostles_fast_end: JulianDate

    def to_dict(self) -> dict[str, list[int]]:
        """Map each event name to its Julian date as a ``[year, month, day]`` list."""
        return {field.name: getattr(self, field.name).as_list() for field in fields(self) if field.name != "year"}


def moveable(year: int) -> Moveable:
    """Return the Julian dates of the paschal cycle for ``year``.

    As with ``easter()``, the year must be a positive integer. Call
    ``to_gregorian()`` on any date to convert it to the civil calendar.

    >>> from paschalion import moveable
    >>> print(moveable(2027).lent_start.to_gregorian())
    2027-03-15
    """
    pascha = easter(year).julian
    saints = pascha.plus_days(56)
    fast_start = saints.plus_days(1)
    return Moveable(
        year=year,
        pascha=pascha,
        triodion_start=pascha.plus_days(-70),
        meatfare=pascha.plus_days(-56),
        cheesefare=pascha.plus_days(-49),
        lent_start=pascha.plus_days(-48),
        palm_sunday=pascha.plus_days(-7),
        midfeast=pascha.plus_days(24),
        ascension=pascha.plus_days(39),
        pentecost=pascha.plus_days(49),
        all_saints=saints,
        apostles_fast_start=fast_start,
        apostles_fast_end=JulianDate(year, 6, 28),
    )
