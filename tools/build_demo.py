"""Build the two GitHub Pages routes from one Julian cycle of the installed package."""

from __future__ import annotations

import argparse
import csv
import html
import json
import os
import re
import shutil
import subprocess
from datetime import date
from pathlib import Path
from typing import Any

from paschalion import JulianDate, easter, moveable

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
OUTPUT = ROOT / "_site"
SITE = "https://sergree.github.io/paschalion/"
FIELDS = ("circle_of_sun", "vruceleto", "circle_of_moon", "foundation", "epact", "key")
DAYS = (
    "triodion_start",
    "meatfare",
    "cheesefare",
    "lent_start",
    "palm_sunday",
    "pascha",
    "midfeast",
    "ascension",
    "pentecost",
    "all_saints",
    "apostles_fast_start",
    "apostles_fast_end",
)


def cycle_days(year: int) -> list[JulianDate]:
    cycle = moveable(year)
    return [getattr(cycle, field) for field in DAYS]


def values(year: int) -> list[int | str]:
    result = easter(year)
    return [getattr(result, field) for field in FIELDS]


def year_data(year: int) -> dict[str, list[int | str]]:
    return {"days": [day.month * 100 + day.day for day in cycle_days(year)], "values": values(year)}


def verify_table() -> None:
    with (ROOT / "tests/data/typikon_2002.csv").open(encoding="utf-8") as file:
        for year, row in zip(range(1997, 2473), csv.DictReader(file), strict=True):
            if year != int(row["year"]) or [row[key] for key in FIELDS] != list(map(str, values(year))):
                raise ValueError(f"Typikon mismatch in {year}")


def data(obj: object) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def fallback(year: int, labels: dict[str, Any]) -> dict[str, str]:
    """Keep the dates readable before JavaScript runs and with scripting disabled."""

    def short(month: int, day: int) -> str:
        return f"{day} {labels['months'][month - 1]}"

    pascha = easter(year)
    old = pascha.julian
    civil = pascha.gregorian
    days = [day.to_gregorian() for day in cycle_days(year)]
    dates = [short(day.month, day.day) for day in days]
    dates[-2:] = [" – ".join(dates[-2:])]
    rows = "".join(
        f"<li><span>{html.escape(label)}</span><strong>{when}</strong></li>"
        for label, when in zip(labels["events"], dates, strict=True)
    )
    nearby = []
    for y in range(year, year + 6):
        result = easter(y).gregorian
        nearby.append(f"<div><span>{y}</span><strong>{short(result.month, result.day)}</strong></div>")
    return {
        "initialyear": str(year),
        "initialiso": str(civil),
        "initialdate": short(civil.month, civil.day),
        "initialold": f"{labels['sunday']} · {short(old.month, old.day)} {labels['old']}",
        "initialsource": labels["match"] if 1997 <= year <= 2472 else labels["outOfTable"],
        "initialdays": rows,
        "initialyears": "".join(nearby),
        "initialvalues": "".join(
            f"<div><dt>{html.escape(label)}</dt><dd>{value}</dd></div>"
            for label, value in zip(labels["terms"], values(year), strict=True)
        ),
    }


def render(lang: str, labels: dict[str, Any], year: int, cycle: str) -> None:
    ru = lang == "ru"
    subpath = "" if ru else "en/"
    canonical = SITE + subpath
    name = labels["name"]
    text = {key: html.escape(value) for key, value in labels.items() if isinstance(value, str)}
    text.update(fallback(year, labels))
    text.update(
        lang=lang,
        title=f"{text['name']} | {text['project']}",
        revision=html.escape(os.environ.get("GITHUB_SHA", "local")),
        base="./" if ru else "../",
        canonical=canonical,
        site=SITE,
        other="en/" if ru else "../",
        otherlang="en" if ru else "ru",
        code="EN" if ru else "RU",
        locale="ru_RU" if ru else "en_US",
        alternate="en_US" if ru else "ru_RU",
        readme="" if ru else "/blob/main/README.en.md",
        structured=data(
            {
                "@context": "https://schema.org",
                "@type": "WebApplication",
                "name": name,
                "applicationCategory": "UtilitiesApplication",
                "operatingSystem": "Any",
                "url": canonical,
                "description": labels["description"],
                "inLanguage": lang,
                "isAccessibleForFree": True,
                "image": f"{SITE}assets/card-{lang}.jpg",
                "author": {"@type": "Person", "name": labels["author"], "url": "https://github.com/sergree"},
            }
        ),
        strings=data(labels),
        cycle=cycle,
        definitions="".join(
            f"<div><dt>{html.escape(term)}</dt><dd>{html.escape(definition)}</dd></div>"
            for term, definition in zip(labels["terms"], labels["definitions"], strict=True)
        ),
    )
    template = (DOCS / "template.html").read_text(encoding="utf-8")
    page = re.sub(r"\{\{(\w+)\}\}", lambda match: text[match[1]], template)
    dest = OUTPUT / subpath
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "index.html").write_text(page, encoding="utf-8", newline="\n")
    manifest = {
        "name": name,
        "short_name": name,
        "lang": lang,
        "start_url": "./" + subpath,
        "scope": "./",
        "display": "standalone",
        "background_color": "#fcf8ef",
        "theme_color": "#fcf8ef",
        "icons": [
            {"src": f"assets/icon-{size}.png", "sizes": f"{size}x{size}", "type": "image/png"} for size in (192, 512)
        ],
    }
    (OUTPUT / f"manifest-{lang}.webmanifest").write_text(data(manifest), encoding="utf-8")


def check_browser() -> None:
    years = [*range(1, 533), 1500, 1583, *range(1899, 2473), 9999, 10000, 100000, 200000]
    years.extend([10**9 - 1, 10**9, 2**53 - 1, 2**53, 2**53 + 1, 10**50 + 123, 10**100 - 1])
    # Pass years through JSON as decimal strings to preserve every digit in JavaScript.
    samples = [[str(year), [str(day.to_gregorian()) for day in cycle_days(year)]] for year in years]
    subprocess.run(["node", str(ROOT / "tools/check_site.cjs")], input=data(samples).encode(), check=True)
    subprocess.run(["node", "--check", str(OUTPUT / "app.js")], check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare browser and Python dates using Node.js")
    args = parser.parse_args()
    verify_table()
    cycle = data([year_data(year) for year in range(1, 533)])
    translations = json.loads((DOCS / "i18n.json").read_text(encoding="utf-8"))
    if translations["ru"].keys() != translations["en"].keys():
        raise ValueError("Translation keys differ")
    today = date.today()
    year = today.year
    if today > easter(year).gregorian.to_date():
        year += 1
    for lang in ("ru", "en"):
        render(lang, translations[lang], year, cycle)
    for name in ("style.css", "calendar.js", "app.js"):
        shutil.copyfile(DOCS / name, OUTPUT / name)
    shutil.copytree(DOCS / "assets", OUTPUT / "assets", dirs_exist_ok=True)
    if args.check:
        check_browser()


if __name__ == "__main__":
    main()
