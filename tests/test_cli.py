from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

from paschalion import __version__
from paschalion.cli import main


def test_text_output(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["2027"]) == 0
    out = capsys.readouterr().out
    assert "Пасха 2027" in out
    assert "19 апреля 2027" in out
    assert "2 мая 2027" in out
    assert "Ъ" in out


def test_moveable_output(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["2027", "--moveable"]) == 0
    out = capsys.readouterr().out
    assert "2 марта 2027 → 15 марта 2027" in out
    assert "7 июня 2027 → 20 июня 2027" in out


def test_english_output(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["2027", "--lang", "en"]) == 0
    out = capsys.readouterr().out
    assert "Pascha 2027" in out
    assert "19 April 2027" in out
    assert "2 May 2027" in out


def test_json_output(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["2027", "--json", "--moveable"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["gregorian_iso"] == "2027-05-02"
    assert data["julian_iso"] == "2027-04-19"
    assert data["key"] == "Ъ"
    assert data["moveable"]["pentecost"] == [2027, 6, 7]


def test_json_output_of_several_years_is_a_list(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["2026", "2027", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert [item["year"] for item in data] == [2026, 2027]


def test_several_years(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["2026", "2027"]) == 0
    assert capsys.readouterr().out.count("Пасха") == 2


def test_year_beyond_9999(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["10000"]) == 0
    assert "18 июня 10000" in capsys.readouterr().out


@pytest.mark.parametrize("year", ["0", "000", "-1", "+5", "1_000", "٢٠٢٧", " 2027", "2027.0"])
def test_bad_year_exits_with_an_error(year: str) -> None:
    with pytest.raises(SystemExit) as error:
        main([year])
    assert error.value.code == 2


def test_cli_accepts_leading_zeros_and_years_beyond_the_site_limit(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["002027", "1" + "0" * 100, "--json"]) == 0
    assert [entry["year"] for entry in json.loads(capsys.readouterr().out)] == [2027, 10**100]


def test_invalid_batch_produces_no_partial_result(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        main(["2027", "0"])
    assert not capsys.readouterr().out


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == f"paschalion {__version__}"


def test_redirected_json_is_utf8() -> None:
    raw = subprocess.check_output(
        [sys.executable, "-m", "paschalion", "1997", "--json"],
        env={**os.environ, "PYTHONIOENCODING": "cp1252"},
    )
    assert json.loads(raw)["key"] == "Ѿ"
