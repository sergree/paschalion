"""Cross-check Orthodox dates within the documented range of dateutil's method 2.

Run with `uv run --with python-dateutil tools/verify.py`. No dependency is added to the package.
"""

from __future__ import annotations

from importlib.metadata import version

from dateutil.easter import EASTER_ORTHODOX  # ty: ignore[import-not-found]
from dateutil.easter import easter as orthodox_date  # ty: ignore[import-not-found]

from paschalion import easter


def main() -> None:
    wrong = []
    for year in range(1583, 4100):
        ours = easter(year).gregorian.to_date()
        theirs = orthodox_date(year, EASTER_ORTHODOX)
        if ours != theirs:
            wrong.append((year, ours, theirs))
    print(f"python-dateutil {version('python-dateutil')} (EASTER_ORTHODOX), 1583-4099")
    print(f"{len(wrong)} differences in 2517 years")
    if wrong:
        raise SystemExit(f"First difference: {wrong[0]}")


if __name__ == "__main__":
    main()
