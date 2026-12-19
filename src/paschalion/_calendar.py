"""Julian and Gregorian date arithmetic for years from 1 onward."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date

_DAYS_BEFORE_MONTH = (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334)
_MONTH_LENGTH = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)

_Rule = Callable[[int], int]


def _julian_leap(year: int) -> bool:
    return year % 4 == 0


def _gregorian_leap(year: int) -> bool:
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def _julian_days_before_year(year: int) -> int:
    y = year - 1
    return 365 * y + y // 4


def _gregorian_days_before_year(year: int) -> int:
    y = year - 1
    return 365 * y + y // 4 - y // 100 + y // 400


def _days_in_month(year: int, month: int, leap: Callable[[int], bool]) -> int:
    return 29 if month == 2 and leap(year) else _MONTH_LENGTH[month - 1]


def _check_year(year: int) -> None:
    if not isinstance(year, int) or isinstance(year, bool) or year < 1:
        raise ValueError(f"year must be a positive integer, got {year!r}")


def _check(leap: Callable[[int], bool], year: int, month: int, day: int) -> None:
    _check_year(year)
    if not isinstance(month, int) or isinstance(month, bool) or not 1 <= month <= 12:
        raise ValueError(f"month must be in 1..12, got {month!r}")
    limit = _days_in_month(year, month, leap)
    if not isinstance(day, int) or isinstance(day, bool) or not 1 <= day <= limit:
        raise ValueError(f"day must be in 1..{limit} for {year}-{month:02d}, got {day!r}")


def _serial_number(days_before_year: _Rule, leap: Callable[[int], bool], year: int, month: int, day: int) -> int:
    return days_before_year(year) + _DAYS_BEFORE_MONTH[month - 1] + int(month > 2 and leap(year)) + day - 1


def _from_serial(cycle: int, days_before_year: _Rule, leap: Callable[[int], bool], n: int) -> tuple[int, int, int]:
    if n < 0:
        raise ValueError("date falls before year 1 in the requested calendar")
    # Within one cycle, leap days can shift this estimate by at most one year.
    blocks, offset = divmod(n, days_before_year(cycle + 1))
    year = blocks * cycle + offset // 365 + 1
    if days_before_year(year) > n:
        year -= 1
    rest = n - days_before_year(year)
    month = 1
    while rest >= _days_in_month(year, month, leap):
        rest -= _days_in_month(year, month, leap)
        month += 1
    return year, month, rest + 1


def _day_count(days: int) -> int:
    if not isinstance(days, int) or isinstance(days, bool):
        raise TypeError("days must be an integer")
    return days


@dataclass(frozen=True)
class JulianDate:
    """A date in the Julian calendar (old style)."""

    year: int
    month: int
    day: int

    def __post_init__(self) -> None:
        """Raise ``ValueError`` if the date is invalid in the Julian calendar."""
        _check(_julian_leap, self.year, self.month, self.day)

    @property
    def _serial(self) -> int:
        return _serial_number(_julian_days_before_year, _julian_leap, self.year, self.month, self.day)

    def as_list(self) -> list[int]:
        """Return the date as ``[year, month, day]``."""
        return [self.year, self.month, self.day]

    def weekday(self) -> int:
        """Return the weekday as an integer from 0 (Monday) to 6 (Sunday)."""
        return (self._serial + 5) % 7

    def plus_days(self, days: int) -> JulianDate:
        """Return a new date shifted by ``days``, using negative values to go back.

        Raise ``ValueError`` if the result precedes year 1.
        """
        year, month, day = _from_serial(4, _julian_days_before_year, _julian_leap, self._serial + _day_count(days))
        return JulianDate(year, month, day)

    def to_gregorian(self) -> GregorianDate:
        """Return the Gregorian date for the same day.

        Raise ``ValueError`` for 1 and 2 January of Julian year 1, which
        fall before the start of Gregorian year 1.
        """
        year, month, day = _from_serial(400, _gregorian_days_before_year, _gregorian_leap, self._serial - 2)
        return GregorianDate(year, month, day)

    def to_date(self) -> date:
        """Return the corresponding Gregorian date as a ``datetime.date``.

        Raise ``ValueError`` if the Gregorian year falls outside 1–9999.
        """
        return self.to_gregorian().to_date()

    def __str__(self) -> str:
        """Format the date as ``YYYY-MM-DD`` with at least four digits for the year."""
        return f"{self.year:04d}-{self.month:02d}-{self.day:02d}"


@dataclass(frozen=True)
class GregorianDate:
    """A date in the Gregorian calendar (new style)."""

    year: int
    month: int
    day: int

    def __post_init__(self) -> None:
        """Raise ``ValueError`` if the date is invalid in the Gregorian calendar."""
        _check(_gregorian_leap, self.year, self.month, self.day)

    @classmethod
    def from_date(cls, value: date) -> GregorianDate:
        """Create a Gregorian date from a ``datetime.date``."""
        return cls(value.year, value.month, value.day)

    @property
    def _serial(self) -> int:
        return _serial_number(_gregorian_days_before_year, _gregorian_leap, self.year, self.month, self.day)

    def as_list(self) -> list[int]:
        """Return the date as ``[year, month, day]``."""
        return [self.year, self.month, self.day]

    def weekday(self) -> int:
        """Return the weekday as an integer from 0 (Monday) to 6 (Sunday)."""
        return self._serial % 7

    def plus_days(self, days: int) -> GregorianDate:
        """Return a new date shifted by ``days``, using negative values to go back.

        Raise ``ValueError`` if the result precedes year 1.
        """
        year, month, day = _from_serial(
            400, _gregorian_days_before_year, _gregorian_leap, self._serial + _day_count(days)
        )
        return GregorianDate(year, month, day)

    def to_julian(self) -> JulianDate:
        """Return the Julian date for the same day."""
        year, month, day = _from_serial(4, _julian_days_before_year, _julian_leap, self._serial + 2)
        return JulianDate(year, month, day)

    def to_date(self) -> date:
        """Return a ``datetime.date`` or raise ``ValueError`` for years after 9999."""
        if self.year > 9999:
            raise ValueError("datetime.date only supports years 1 through 9999")
        return date(self.year, self.month, self.day)

    def __str__(self) -> str:
        """Format the date as ``YYYY-MM-DD`` with at least four digits for the year."""
        return f"{self.year:04d}-{self.month:02d}-{self.day:02d}"


JulianOrGregorianDate = JulianDate | GregorianDate
