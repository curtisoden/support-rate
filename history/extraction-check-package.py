"""Offline, installed-package checks for a reviewed standalone snapshot."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import re
import subprocess
import sys
import tarfile
import tomllib
import venv
import zipfile
from pathlib import Path, PurePosixPath


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def checked_file(root: Path, name: str, expected_hash: str) -> Path:
    relative = PurePosixPath(name)
    if relative.is_absolute() or ".." in relative.parts or not relative.parts:
        raise ValueError("UNSAFE_SOURCE_PATH")
    path = root.joinpath(*relative.parts)
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("SOURCE_SYMLINK")
    if sha256(path.read_bytes()) != expected_hash:
        raise ValueError("SOURCE_HASH_MISMATCH")
    return path


def verify_package(package: Path) -> dict:
    provenance = json.loads((package / "PROVENANCE.json").read_bytes())
    for row in provenance["files"]:
        checked_file(package, row["destination"], row["export_sha256"])
    metadata = tomllib.loads((package / "pyproject.toml").read_text())["project"]
    for name in ("name", "version"):
        if metadata[name] != provenance[name]:
            raise ValueError("PACKAGE_IDENTITY_MISMATCH")
    if metadata.get("dependencies", []) != provenance["dependencies"]:
        raise ValueError("DEPENDENCY_PIN_MISMATCH")
    expected = {row["destination"] for row in provenance["files"]}
    expected |= {"PROVENANCE.json", ".gitignore", "DEPENDENCY_SOURCES.json"}
    ignored = {".git", ".dependency-source", "__pycache__", ".pytest_cache", ".ruff_cache"}
    actual = set()
    for directory, dirs, files in os.walk(package, followlinks=False):
        for name in dirs:
            if (Path(directory) / name).is_symlink():
                raise ValueError("SOURCE_SYMLINK")
        dirs[:] = [d for d in dirs if d not in ignored]
        for name in files:
            path = Path(directory) / name
            if path.is_symlink():
                raise ValueError("SOURCE_SYMLINK")
            if name != ".git":
                actual.add(path.relative_to(package).as_posix())
    if actual != expected:
        raise ValueError("SOURCE_INVENTORY_MISMATCH")
    return provenance


def dependency_packages(package: Path, source: Path, provenance: dict) -> list[Path]:
    lock = json.loads((package / "DEPENDENCY_SOURCES.json").read_bytes())
    if lock["source_commit"] != provenance["source_commit"]:
        raise ValueError("DEPENDENCY_SOURCE_IDENTITY_MISMATCH")
    if not re.fullmatch(r"[0-9a-f]{40}", lock["source_commit"]):
        raise ValueError("DEPENDENCY_SOURCE_IDENTITY_MISMATCH")
    if [f"{d['name']}=={d['version']}" for d in lock["dependencies"]] != provenance["dependencies"]:
        raise ValueError("DEPENDENCY_PIN_MISMATCH")
    packages = []
    if lock["dependencies"]:
        head = (
            subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"])
            .decode()
            .strip()
        )
        if head != lock["source_commit"]:
            raise ValueError("DEPENDENCY_SOURCE_COMMIT_MISMATCH")
    for dep in lock["dependencies"]:
        for name, digest in dep["files"].items():
            checked_file(source, name, digest)
        prefix = PurePosixPath(dep["path"])
        if prefix.is_absolute() or ".." in prefix.parts:
            raise ValueError("UNSAFE_SOURCE_PATH")
        root = source.joinpath(*prefix.parts)
        tracked = (
            subprocess.check_output(
                [
                    "git",
                    "-C",
                    str(source),
                    "ls-tree",
                    "-r",
                    "--name-only",
                    lock["source_commit"],
                    "--",
                    str(prefix),
                ]
            )
            .decode()
            .splitlines()
        )
        extra = subprocess.check_output(
            [
                "git",
                "-C",
                str(source),
                "ls-files",
                "--others",
                "--exclude-standard",
                "--",
                str(prefix),
            ]
        )
        if set(tracked) != set(dep["files"]) or extra.strip():
            raise ValueError("DEPENDENCY_SOURCE_INVENTORY_MISMATCH")
        # Dependencies in this six-package contract have no runtime dependencies.
        metadata = tomllib.loads((root / "pyproject.toml").read_text())["project"]
        if (metadata["name"], metadata["version"], metadata.get("dependencies", [])) != (
            dep["name"],
            dep["version"],
            [],
        ):
            raise ValueError("DEPENDENCY_PACKAGE_MISMATCH")
        packages.append(root)
    return packages


def run(args: list, *, cwd: Path | None = None) -> str:
    result = subprocess.run(
        list(map(str, args)), cwd=cwd, check=True, capture_output=True, text=True
    )
    return result.stdout


def verify_tools(package: Path, tools: Path) -> None:
    hashes = set()
    for line in (package / "ci/requirements-ci.txt").read_text().splitlines():
        match = re.fullmatch(r"([A-Za-z0-9_-]+)==([^ ]+) --hash=sha256:([0-9a-f]{64})", line)
        if not match or importlib.metadata.version(match[1]) != match[2]:
            raise ValueError("BUILD_TOOL_VERSION_MISMATCH")
        hashes.add(match[3])
    actual = {sha256(path.read_bytes()) for path in tools.glob("*.whl")}
    if actual != hashes:
        raise ValueError("BUILD_TOOL_WHEEL_HASH_MISMATCH")


def check(package: Path, source: Path, tools: Path, output: Path) -> dict:
    if sys.version_info[:2] != (3, 12):
        raise ValueError("PYTHON_312_REQUIRED")
    package, source, tools, output = (p.resolve() for p in (package, source, tools, output))
    if (
        output == package
        or package in output.parents
        or output == source
        or source in output.parents
    ):
        raise ValueError("OUTPUT_MUST_BE_OUTSIDE_SOURCES")
    provenance = verify_package(package)
    dependencies = dependency_packages(package, source, provenance)
    verify_tools(package, tools)
    output.mkdir(parents=True, exist_ok=False)
    wheelhouse = output / "wheels"
    wheelhouse.mkdir()
    for root in [*dependencies, package]:
        run([sys.executable, "-m", "hatchling", "build", "-t", "wheel", "-d", wheelhouse], cwd=root)
    run([sys.executable, "-m", "hatchling", "build", "-t", "sdist", "-d", output], cwd=package)
    (sdist,) = output.glob("*.tar.gz")
    unpacked = output / "sdist"
    with tarfile.open(sdist) as archive:
        archive.extractall(unpacked, filter="data")
    (unpacked_root,) = unpacked.iterdir()
    rebuilt = output / "rebuilt"
    run(
        [sys.executable, "-m", "hatchling", "build", "-t", "wheel", "-d", rebuilt],
        cwd=unpacked_root,
    )
    (rebuilt_wheel,) = rebuilt.glob("*.whl")
    with (
        zipfile.ZipFile(wheelhouse / rebuilt_wheel.name) as first,
        zipfile.ZipFile(rebuilt_wheel) as second,
    ):
        if sorted(first.namelist()) != sorted(second.namelist()) or any(
            first.read(name) != second.read(name) for name in first.namelist()
        ):
            raise ValueError("SDIST_REBUILD_MISMATCH")
        (notice,) = [p for p in first.namelist() if p.endswith(".dist-info/licenses/LICENSE")]
        if first.read(notice) != (package / "LICENSE").read_bytes():
            raise ValueError("LICENSE_MISMATCH")
    environment = output / "installed"
    venv.EnvBuilder(with_pip=True).create(environment)
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    run(
        [python, "-I", "-m", "pip", "install", "--no-index", "--find-links", tools, "pytest==9.0.2"]
    )
    run(
        [
            python,
            "-I",
            "-m",
            "pip",
            "install",
            "--no-index",
            "--find-links",
            wheelhouse,
            f"{provenance['name']}=={provenance['version']}",
        ]
    )
    run([python, "-I", "-m", "pip", "check"])
    run(
        [
            python,
            "-I",
            "-c",
            "import importlib.util as u; "
            "assert all(u.find_spec(n) is None for n in "
            "('synthetic_truth','asrs_study','spacy','numpy','requests','jsonschema'))",
        ]
    )
    tests = run([python, "-I", "-m", "pytest", "-q", "-o", "pythonpath="], cwd=package)
    distributions = sorted([*wheelhouse.glob("*.whl"), sdist])
    report = {
        "name": provenance["name"],
        "version": provenance["version"],
        "source_commit": provenance["source_commit"],
        "sdist_rebuild_member_parity": True,
        "installed_tests": tests.strip(),
        "distributions": {p.name: sha256(p.read_bytes()) for p in distributions},
    }
    (output / "package-check.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--dependency-source", type=Path, required=True)
    parser.add_argument("--tools-wheelhouse", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(
        json.dumps(
            check(args.package, args.dependency_source, args.tools_wheelhouse, args.output),
            indent=2,
        )
    )
