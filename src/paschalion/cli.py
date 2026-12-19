"""Command-line output for Orthodox Pascha, feasts and fasts."""

from __future__ import annotations

import argparse
import json
import sys
from typing import TYPE_CHECKING, Any

from . import __version__
from ._moveable import moveable
from ._paschalion import easter

if TYPE_CHECKING:
    from ._calendar import JulianDate, JulianOrGregorianDate

_MONTHS: dict[str, tuple[str, ...]] = {
    "ru": (
        "января",
        "февраля",
        "марта",
        "апреля",
        "мая",
        "июня",
        "июля",
        "августа",
        "сентября",
        "октября",
        "ноября",
        "декабря",
    ),
    "en": (
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    ),
}

_TEXT = {
    "ru": {
        "pascha": "Пасха {year}",
        "julian": "старый стиль",
        "gregorian": "новый стиль",
        "key": "ключ границ",
        "from_adam": "от Адама",
        "circle_of_sun": "круг солнца",
        "circle_of_moon": "круг луны",
        "vruceleto": "вруцелето",
        "foundation": "основание",
        "epact": "епакта",
        "moveable": "Подвижные дни {year} (старый стиль → новый стиль)",
        "triodion_start": "Неделя о мытаре и фарисее",
        "meatfare": "Неделя мясопустная",
        "cheesefare": "Неделя сыропустная",
        "lent_start": "Начало Великого поста",
        "palm_sunday": "Вход Господень в Иерусалим",
        "midfeast": "Преполовение",
        "ascension": "Вознесение Господне",
        "pentecost": "День Святой Троицы",
        "all_saints": "Неделя всех святых",
        "fast": "Петров пост",
    },
    "en": {
        "pascha": "Pascha {year}",
        "julian": "old style",
        "gregorian": "new style",
        "key": "key of boundaries",
        "from_adam": "Byzantine year",
        "circle_of_sun": "solar cycle",
        "circle_of_moon": "lunar cycle",
        "vruceleto": "vruceleto",
        "foundation": "foundation",
        "epact": "epact",
        "moveable": "Moveable days of {year} (old style to new style)",
        "triodion_start": "Sunday of the Publican and Pharisee",
        "meatfare": "Meatfare Sunday",
        "cheesefare": "Cheesefare Sunday",
        "lent_start": "Beginning of Great Lent",
        "palm_sunday": "Palm Sunday",
        "midfeast": "Midfeast",
        "ascension": "Ascension",
        "pentecost": "Pentecost",
        "all_saints": "All Saints Sunday",
        "fast": "Apostles' fast",
    },
}

_VALUES = ("from_adam", "circle_of_sun", "vruceleto", "circle_of_moon", "foundation", "epact", "key")
_MOVEABLE_LABELS = (
    "triodion_start",
    "meatfare",
    "cheesefare",
    "lent_start",
    "palm_sunday",
    "midfeast",
    "ascension",
    "pentecost",
    "all_saints",
)


def _day(value: JulianOrGregorianDate, lang: str) -> str:
    return f"{value.day} {_MONTHS[lang][value.month - 1]} {value.year}"


def _both(value: JulianDate, lang: str) -> str:
    return f"{_day(value, lang)} → {_day(value.to_gregorian(), lang)}"


def _rows(text: dict[str, str], rows: list[tuple[str, str]]) -> list[str]:
    width = max(len(text[label]) for label, _ in rows) + 2
    return [f"  {text[label]:<{width}}{value}" for label, value in rows]


def _report(year: int, lang: str, with_moveable: bool) -> str:
    text = _TEXT[lang]
    pascha = easter(year)
    lines = [text["pascha"].format(year=year)]
    dates = [("julian", _day(pascha.julian, lang)), ("gregorian", _day(pascha.gregorian, lang))]
    values = [(name, str(getattr(pascha, name))) for name in _VALUES]
    lines += _rows(text, dates + values)
    if with_moveable:
        cycle = moveable(year)
        rows = [(name, _both(getattr(cycle, name), lang)) for name in _MOVEABLE_LABELS]
        start, end = cycle.apostles_fast_start, cycle.apostles_fast_end
        fast = f"{_day(start, lang)} – {_day(end, lang)}"
        fast += f" → {_day(start.to_gregorian(), lang)} – {_day(end.to_gregorian(), lang)}"
        rows.append(("fast", fast))
        lines += ["", text["moveable"].format(year=year), *_rows(text, rows)]
    return "\n".join(lines)


def _json(year: int, with_moveable: bool) -> dict[str, Any]:
    result: dict[str, Any] = easter(year).to_dict()
    if with_moveable:
        result["moveable"] = moveable(year).to_dict()
    return result


def _year(value: str) -> int:
    if not value.isascii() or not value.isdecimal() or not value.strip("0"):
        raise argparse.ArgumentTypeError("expected a positive year using digits 0-9")
    return int(value)


def main(argv: list[str] | None = None) -> int:
    """Print results for one or more years and return zero on success.

    Pass arguments without the program name. If ``argv`` is omitted, read
    the command line. Invalid arguments raise ``SystemExit`` with status 2.
    """
    parser = argparse.ArgumentParser(
        prog="paschalion",
        description="Orthodox Pascha and the moveable days of a year, by the Typikon.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("year", type=_year, nargs="+", help="a positive year, for example 2027")
    parser.add_argument("-m", "--moveable", action="store_true", help="include the moveable feasts and fasts")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    parser.add_argument("--lang", choices=sorted(_TEXT), default="ru", help="output language")
    args = parser.parse_args(argv)

    if args.json:
        records = [_json(year, args.moveable) for year in args.year]
        output = json.dumps(records[0] if len(records) == 1 else records, ensure_ascii=False, indent=2)
    else:
        output = "\n\n".join(_report(year, args.lang, args.moveable) for year in args.year)

    # Redirected Windows streams may use a code page without Church Slavonic letters.
    if argv is None and not sys.stdout.isatty() and hasattr(sys.stdout, "buffer"):
        sys.stdout.buffer.write((output + "\n").encode("utf-8"))
    else:
        print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
