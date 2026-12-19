"""Check the release tag, package metadata and distribution contents."""

from __future__ import annotations

import io
import subprocess
import sys
import tarfile
import zipfile
from importlib.metadata import version
from pathlib import Path

import pytest
import yaml

import paschalion

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib

ROOT = Path(__file__).resolve().parents[1]
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]


def test_version_matches_the_installed_package_and_project() -> None:
    assert paschalion.__version__ == version("paschalion") == VERSION


def test_citation_tracks_the_project() -> None:
    citation = yaml.safe_load((ROOT / "CITATION.cff").read_text(encoding="utf-8"))
    assert citation["version"] == VERSION
    assert citation["license"] == "MIT"


def _release(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "tools/release.py", *args], cwd=ROOT, capture_output=True, text=True)


def test_release_tag() -> None:
    result = _release("--tag", VERSION)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    "tag",
    [f"v{VERSION}", f"{VERSION}.dev1", f"0{VERSION}", "1.2.3.4", f"{int(VERSION.split('.')[0]) + 1}.0.0"],
)
def test_rejects_bad_tags(tag: str) -> None:
    result = _release("--tag", tag)
    assert result.returncode == 1
    assert "Expected tag" in result.stderr


@pytest.mark.parametrize("broken", ["wheel", "sdist"])
@pytest.mark.parametrize("problem", ["marker", "metadata", "corrupt"])
def test_identifies_incomplete_distributions(tmp_path: Path, broken: str, problem: str) -> None:
    stem = f"paschalion-{VERSION}"
    wheel = tmp_path / f"{stem}-py3-none-any.whl"
    source = tmp_path / f"{stem}.tar.gz"
    metadata = f"Name: paschalion\nVersion: {VERSION}\n".encode()
    with zipfile.ZipFile(wheel, "w") as archive:
        if (broken, problem) != ("wheel", "metadata"):
            archive.writestr(f"{stem}.dist-info/METADATA", metadata)
        if (broken, problem) != ("wheel", "marker"):
            archive.writestr("paschalion/py.typed", b"")
    with tarfile.open(source, "w:gz") as sdist:
        if (broken, problem) != ("sdist", "metadata"):
            info = tarfile.TarInfo(f"{stem}/PKG-INFO")
            info.size = len(metadata)
            sdist.addfile(info, io.BytesIO(metadata))
        if (broken, problem) != ("sdist", "marker"):
            sdist.addfile(tarfile.TarInfo(f"{stem}/src/paschalion/py.typed"))

    path = wheel if broken == "wheel" else source
    if problem == "corrupt":
        path.write_bytes(b"invalid archive")
    result = _release("--dist", str(tmp_path))
    assert result.returncode == 1
    assert path.name in result.stderr
    assert "Traceback" not in result.stderr
    if problem == "marker":
        assert "py.typed" in result.stderr
    elif problem == "metadata":
        assert ("METADATA" if broken == "wheel" else "PKG-INFO") in result.stderr
    else:
        assert "Cannot read" in result.stderr
