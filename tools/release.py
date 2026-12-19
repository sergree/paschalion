"""Check the tag before building and both distributions before publishing."""

from __future__ import annotations

import argparse
import re
import sys
import tarfile
import zipfile
from email.parser import BytesParser
from pathlib import Path

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib

ROOT = Path(__file__).resolve().parents[1]


def check_tag(tag: str, version: str) -> None:
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version):
        raise SystemExit("Expected X.Y.Z in pyproject.toml")
    if tag != version:
        raise SystemExit(f"Expected tag {version}, got {tag!r}")


def wheel_metadata(wheel: Path, stem: str) -> bytes:
    metadata = f"{stem}.dist-info/METADATA"
    try:
        with zipfile.ZipFile(wheel) as archive:
            for name in (metadata, "paschalion/py.typed"):
                if name not in archive.namelist():
                    raise SystemExit(f"Missing {name} in {wheel.name}")
            return archive.read(metadata)
    except (OSError, EOFError, zipfile.BadZipFile) as exc:
        raise SystemExit(f"Cannot read {wheel.name}: {exc}") from None


def source_metadata(source: Path, stem: str) -> bytes:
    metadata = f"{stem}/PKG-INFO"
    try:
        with tarfile.open(source) as archive:
            files = {member.name for member in archive if member.isfile()}
            for name in (metadata, f"{stem}/src/paschalion/py.typed"):
                if name not in files:
                    raise SystemExit(f"Missing {name} in {source.name}")
            info = archive.extractfile(metadata)
            if info is None:
                raise SystemExit(f"Cannot read {metadata} in {source.name}")
            return info.read()
    except (OSError, EOFError, tarfile.TarError) as exc:
        raise SystemExit(f"Cannot read {source.name}: {exc}") from None


def check_archives(folder: Path, version: str) -> None:
    stem = f"paschalion-{version}"
    wheel = folder / f"{stem}-py3-none-any.whl"
    source = folder / f"{stem}.tar.gz"
    if {entry for entry in folder.iterdir() if not entry.name.startswith(".")} != {source, wheel}:
        raise SystemExit(f"Expected one wheel and one sdist for {stem}")
    for path, data in ((wheel, wheel_metadata(wheel, stem)), (source, source_metadata(source, stem))):
        meta = BytesParser().parsebytes(data)
        if meta["Name"] != "paschalion" or meta["Version"] != version or meta["Requires-Dist"]:
            raise SystemExit(f"Unexpected project, version or runtime dependency in {path.name}")
        print(f"{path.name} OK")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--tag")
    mode.add_argument("--dist", type=Path)
    args = parser.parse_args()
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    if args.tag is not None:
        check_tag(args.tag, version)
    else:
        check_archives(args.dist, version)


if __name__ == "__main__":
    main()
