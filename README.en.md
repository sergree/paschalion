# Paschalion

[![CI](https://github.com/sergree/paschalion/actions/workflows/ci.yml/badge.svg)](https://github.com/sergree/paschalion/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/paschalion?label=PyPI)](https://pypi.org/project/paschalion/)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-18514a)](https://github.com/sergree/paschalion/blob/main/pyproject.toml)
[![MIT](https://img.shields.io/badge/License-MIT-993b26)](https://github.com/sergree/paschalion/blob/main/LICENSE)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25426026.svg)](https://doi.org/10.5281/zenodo.25426026)

[Find the date of Orthodox Easter](https://sergree.github.io/paschalion/en/) | [По-русски](https://github.com/sergree/paschalion/blob/main/README.md)

> Orthodox Easter until the end of time

When does Great Lent start? What day is Pentecost? Paschalion calculates Orthodox Easter and the moveable feasts and fasts using the Alexandrian computus. It has no runtime dependencies.

## Installation

```sh
python -m pip install paschalion
```

Requires Python 3.10 or later. To install from a checkout, run `python -m pip install .`.

## Example

```python
from paschalion import easter, moveable

pascha = easter(2027)
print(pascha.julian)  # 2027-04-19, old style
print(pascha.gregorian)  # 2027-05-02, new style
print(pascha.key)  # Ъ

days = moveable(2027)
print(days.lent_start.to_gregorian())  # 2027-03-15
print(days.pentecost.to_gregorian())  # 2027-06-20
```

`pascha.julian` and `pascha.gregorian` give the date of the same Orthodox Easter in the two calendars. `JulianDate` and `GregorianDate` support `plus_days(n)`, `weekday()` and conversion between calendars. The `to_date()` method returns the Gregorian date as a `datetime.date` for years 1 through 9999.

## Command line

With [uv](https://docs.astral.sh/uv/), you can run the command without installing the package first.

```sh
uvx paschalion 2027 --lang en
```

If you installed Paschalion with pip, run the command directly.

```console
$ paschalion 2027 --lang en
Pascha 2027
  old style          19 April 2027
  new style          2 May 2027
  Byzantine year     7535
  solar cycle        3
  vruceleto          3
  lunar cycle        11
  foundation         4
  epact              17
  key of boundaries  Ъ
```

```sh
paschalion 2027 --moveable --lang en
python -m paschalion 2026 2027 2028 --json
```

Text output defaults to Russian. JSON output is an object for one year and an array for several. With `--moveable`, the `moveable` field contains Julian dates as `[year, month, day]` lists.

## Moveable days

`moveable(year)` returns Julian dates. Both endpoints of the Apostles' Fast are inclusive.

| Field | Observance | Days from Pascha |
| --- | --- | ---: |
| `triodion_start` | Sunday of the Publican and Pharisee | -70 |
| `meatfare` | Meatfare Sunday | -56 |
| `cheesefare` | Forgiveness Sunday | -49 |
| `lent_start` | Beginning of Great Lent | -48 |
| `palm_sunday` | Palm Sunday | -7 |
| `pascha` | Orthodox Easter | 0 |
| `midfeast` | Mid-Pentecost | +24 |
| `ascension` | Ascension | +39 |
| `pentecost` | Pentecost | +49 |
| `all_saints` | All Saints Sunday | +56 |
| `apostles_fast_start` | First day of the Apostles' Fast | +57 |
| `apostles_fast_end` | Last day of the Apostles' Fast | 28 June, Julian |

## The paschal tables

`easter(year)` also gives the Byzantine year (`from_adam`), solar cycle (`circle_of_sun`), `vruceleto`, lunar cycle (`circle_of_moon`), `foundation`, `epact` and the key of boundaries (`key`). The 35 key letters correspond to the possible dates of Pascha from 22 March to 25 April in the Julian calendar.

The [test fixture](https://github.com/sergree/paschalion/blob/main/tests/data/typikon_2002.csv) covers 1997-2472. Six values in each of the 476 rows were visually checked against a scan of the 2002 Typikon. The [source notes](https://github.com/sergree/paschalion/blob/main/tests/data/SOURCES.md) describe the method and explain why the indiction column is checked separately.

## Until the end of time?

Paschalion uses the Alexandrian computus for any year from AD 1 onward, including years beyond 9999. The Julian dates of Easter repeat every 532 years. When converting to Gregorian dates, Paschalion accounts for the gap between the calendars. At Easter, the gap is 13 days in 2027 and 14 days in 2100.

In the past, churches may have used different rules to determine the date of Easter. Future dates assume the Church continues to use the Alexandrian computus.

## Comparison with python-dateutil

| Result | Paschalion | [dateutil.easter](https://dateutil.readthedocs.io/en/stable/easter.html) with `EASTER_ORTHODOX` |
| --- | --- | --- |
| Gregorian date of Orthodox Easter | Any year from AD 1 | 1583-4099 (documented range) |
| Easter in 2027 | 2 May | 2 May |
| Julian and Gregorian dates | Both in one call | Gregorian only |
| Dates of feasts and fasts | `moveable(year)` | Calculate separately |
| Values from the Typikon | Six, including the key of boundaries | None |

The dates of Orthodox Easter [matched in all 2517 years](https://github.com/sergree/paschalion/blob/main/tools/verify.py) from 1583 to 4099.

## Development

```sh
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run ty check
uv run python -m pytest
uv run --with python-dateutil tools/verify.py
uv run tools/build_demo.py --check
```

The browser checks require Node.js. Omit `--check` to build with Python alone. To preview the site, start a local server.

```sh
uv run python -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Open the [English](http://127.0.0.1:8000/en/) or [Russian](http://127.0.0.1:8000/) page.

[Changelog](https://github.com/sergree/paschalion/blob/main/CHANGELOG.md) | [Citation](https://github.com/sergree/paschalion/blob/main/CITATION.cff) | [MIT license](https://github.com/sergree/paschalion/blob/main/LICENSE)
