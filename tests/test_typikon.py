"""Compare every row with the reviewed fixture, including the two year columns."""

from __future__ import annotations

import csv
from pathlib import Path

from paschalion import KEY_LETTERS, easter

DATA = Path(__file__).parent / "data" / "typikon_2002.csv"


def test_printed_table() -> None:
    with DATA.open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    assert [int(row["year"]) for row in rows] == list(range(1997, 2473))
    assert {row["key"] for row in rows} == set(KEY_LETTERS)
    for row in rows:
        year = int(row["year"])
        # This printed column uses a different epoch from the Byzantine indiction.
        assert int(row.pop("indiction")) == (year - 2000) % 15 + 1
        pascha = easter(year)
        actual = pascha.to_dict()
        assert {field: str(actual[field]) for field in row} == row, year
        assert KEY_LETTERS.index(row["key"]) == (pascha.julian.month - 3) * 31 + pascha.julian.day - 22
