"""Make proof sheets of the Typikon cells, grouped by the values in the CSV.

Render the seven pages with Poppler at 200 dpi, then pass the directory of
PNGs as described in tests/data/SOURCES.md. This tool performs no OCR.
"""
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=11"]
# ///

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw  # ty: ignore[import-not-found]

TABLE = Path(__file__).resolve().parents[1] / "tests" / "data" / "typikon_2002.csv"
# Measured first/last positions of the central rule, first/last row centres
# in each half, and column edges relative to the rule at 200 dpi.
PAGES = [
    (
        (710, 700),
        (343, 1964),
        (348, 1969),
        (-355, -307, -259, -211, -163, -116, -65, -9),
        (257, 304, 352, 400, 448, 496, 544, 600),
    ),
    (
        (683, 688),
        (353, 1961),
        (350, 1959),
        (-349, -302, -255, -208, -161, -114, -65, -9),
        (256, 303, 351, 398, 446, 493, 541, 597),
    ),
    (
        (714, 703),
        (329, 1936),
        (333, 1940),
        (-354, -306, -258, -210, -162, -115, -65, -9),
        (255, 303, 351, 398, 445, 492, 540, 596),
    ),
    (
        (669, 673),
        (354, 1959),
        (352, 1957),
        (-351, -303, -256, -209, -162, -114, -65, -9),
        (257, 304, 351, 398, 445, 492, 540, 596),
    ),
    (
        (713, 712),
        (335, 1926),
        (336, 1926),
        (-347, -300, -253, -206, -160, -113, -65, -9),
        (251, 297, 344, 391, 437, 483, 531, 587),
    ),
    (
        (672, 672),
        (360, 1955),
        (360, 1955),
        (-347, -301, -254, -207, -160, -113, -65, -9),
        (253, 299, 346, 393, 440, 487, 535, 591),
    ),
    (
        (705, 706),
        (337, 1280),
        (336, 1280),
        (-351, -304, -257, -210, -163, -115, -65, -9),
        (253, 300, 347, 394, 441, 488, 536, 592),
    ),
]
COLUMNS = ("indiction", "circle_of_sun", "vruceleto", "circle_of_moon", "foundation", "epact", "key")


def make_sheets(root: Path) -> None:
    with TABLE.open(encoding="utf-8") as file:
        rows = list(csv.DictReader(line for line in file if not line.startswith("#")))
    groups = {name: defaultdict(list) for name in COLUMNS}
    for page, (rule, left, right, lcols, rcols) in enumerate(PAGES, 1162):
        image = Image.open(root / f"f-{page}.png").convert("L")
        count = 22 if page == 1168 else 36
        for half, (bounds, edges) in enumerate(((left, lcols), (right, rcols))):
            for index in range(count):
                row = rows[(page - 1162) * 72 + half * count + index]
                fraction = index / (count - 1)
                x = round(rule[0] + fraction * (rule[1] - rule[0]))
                y = round(bounds[0] + fraction * (bounds[1] - bounds[0]))
                for col, name in enumerate(COLUMNS):
                    cell = image.crop((x + edges[col], y - 21, x + edges[col + 1], y + 22))
                    groups[name][row[name]].append((row["year"], cell))
    width = 20
    for name, group in groups.items():
        lines = sum((len(cells) + width - 1) // width for cells in group.values())
        sheet = Image.new("L", (54 + width * 58, lines * 59), 240)
        draw = ImageDraw.Draw(sheet)
        top = 0
        for value, cells in sorted(group.items(), key=lambda item: int(item[0]) if item[0].isdigit() else item[0]):
            draw.text((3, top + 9), value if value.isdigit() else f"{ord(value):04X}", fill=0, size=16)
            for i, (year, cell) in enumerate(cells):
                a = 54 + (i % width) * 58
                b = top + (i // width) * 59
                sheet.paste(cell, (a, b))
                draw.text((a + 4, b + 42), year, fill=65, size=12)
            top += ((len(cells) + width - 1) // width) * 59
            draw.line((0, top - 1, sheet.width, top - 1), fill=140)
        sheet.save(root / f"{name}.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    make_sheets(parser.parse_args().directory)
