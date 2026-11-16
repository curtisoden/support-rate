"""Offline installed checks for independently owned, committed library sources."""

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
from email.parser import BytesParser
from pathlib import Path, PurePosixPath


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def wheel_member_hashes(path: Path) -> dict[str, str]:
    """Separate logical wheel contents from ZIP metadata/compression differences."""
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if len(set(names)) != len(names):
            raise ValueError("WHEEL_DUPLICATE_MEMBER")
        return {name: sha256(archive.read(name)) for name in sorted(names)}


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


sys.path.insert(0, str(Path(__file__).resolve().parent))


def verify_owned_source(package: Path, commit: str) -> dict:
    """Verify committed input bytes without consulting monorepository sources."""
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("OWNED_COMMIT_INVALID")

    def git(*args):
        return subprocess.check_output(["git", "-C", str(package), *args])

    if git("rev-parse", "HEAD").decode().strip() != commit:
        raise ValueError("OWNED_HEAD_MISMATCH")
    tracked = git("ls-tree", "-r", "--name-only", "-z", commit).decode().split("\0")[:-1]
    for name in tracked:
        relative = PurePosixPath(name)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("OWNED_PATH_INVALID")
        path = package.joinpath(*relative.parts)
        if any(p.is_symlink() for p in (path, *path.parents)):
            raise ValueError("OWNED_SOURCE_SYMLINK")
        if path.read_bytes() != git("show", commit + ":" + name):
            raise ValueError("OWNED_COMMITTED_BYTES_MISMATCH")
    ignored = {
        ".git",
        "__pycache__",
        ".pytest_cache",
        ".ruff_cache",
        ".dependency-wheels",
        ".release-wheels",
    }
    actual = set()
    for directory, dirs, files in os.walk(package, followlinks=False):
        for name in dirs:
            if (Path(directory) / name).is_symlink():
                raise ValueError("OWNED_SOURCE_SYMLINK")
        dirs[:] = [name for name in dirs if name not in ignored]
        for name in files:
            path = Path(directory) / name
            if path.is_symlink():
                raise ValueError("OWNED_SOURCE_SYMLINK")
            actual.add(path.relative_to(package).as_posix())
    if actual != set(tracked):
        raise ValueError("OWNED_SOURCE_INVENTORY_MISMATCH")
    owner = json.loads((package / "SOURCE_OWNER.json").read_bytes())
    metadata = tomllib.loads((package / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    if (
        owner.get("schema") != "standalone-source-owner-v1"
        or owner.get("repository") != "curtisoden/" + metadata["name"]
        or owner.get("name") != metadata["name"]
        or owner.get("version") != metadata["version"]
        or metadata.get("dependencies", []) != owner.get("dependencies")
    ):
        raise ValueError("OWNED_IDENTITY_MISMATCH")
    from private_wheels import validate_lock

    rows = validate_lock(json.loads((package / "PRIVATE_WHEELS.json").read_bytes()))
    private = [
        pin for pin in owner["dependencies"] if pin.split("==")[0] in {row["name"] for row in rows}
    ]
    if private != [row["name"] + "==" + row["version"] for row in rows]:
        raise ValueError("OWNED_PRIVATE_DEPENDENCY_MISMATCH")
    external = [pin for pin in owner["dependencies"] if pin not in private]
    if external not in ([], ["numpy==1.26.4", "scipy==1.14.1"]):
        raise ValueError("OWNED_EXTERNAL_DEPENDENCY_MISMATCH")
    return {
        **owner,
        "source_commit": commit,
        "external_dependencies": external,
        "tracked_files": len(tracked),
    }


def run(args: list, *, cwd: Path | None = None) -> str:
    try:
        result = subprocess.run(
            list(map(str, args)), cwd=cwd, check=True, capture_output=True, text=True
        )
    except subprocess.CalledProcessError as error:
        # These offline build/pip/test commands do not receive credentials.
        # Preserve the failure exception while making its diagnostics visible.
        print(error.stdout or "", end="", file=sys.stdout)
        print(error.stderr or "", end="", file=sys.stderr)
        raise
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


def verify_runtime_wheels(package: Path, wheelhouse: Path | None, provenance: dict) -> dict:
    """Accept exactly one hash-locked binary wheel for each declared external pin."""
    pins = provenance.get("external_dependencies", [])
    if not pins:
        if wheelhouse is not None:
            raise ValueError("UNEXPECTED_RUNTIME_WHEELHOUSE")
        return {}
    if wheelhouse is None or not wheelhouse.is_dir() or wheelhouse.is_symlink():
        raise ValueError("RUNTIME_WHEELHOUSE_REQUIRED")
    approved = {}
    for line in (package / "ci/requirements-runtime.txt").read_text().splitlines():
        match = re.fullmatch(
            r"([a-z][a-z0-9-]*==[0-9][a-zA-Z0-9.]*)"
            r"((?: --hash=sha256:[0-9a-f]{64})+)",
            line,
        )
        if not match or match[1] in approved:
            raise ValueError("RUNTIME_REQUIREMENTS_INVALID")
        approved[match[1]] = set(re.findall(r"sha256:([0-9a-f]{64})", match[2]))
    if list(approved) != pins:
        raise ValueError("RUNTIME_PIN_MISMATCH")
    observed = {}
    for path in wheelhouse.iterdir():
        if path.is_symlink() or not path.is_file() or path.suffix != ".whl":
            raise ValueError("RUNTIME_WHEEL_INVENTORY_INVALID")
        digest = sha256(path.read_bytes())
        try:
            with zipfile.ZipFile(path) as archive:
                names = [n for n in archive.namelist() if n.endswith(".dist-info/METADATA")]
                if len(names) != 1:
                    raise ValueError
                metadata = BytesParser().parsebytes(archive.read(names[0]))
                pin = metadata["Name"].lower().replace("_", "-") + "==" + metadata["Version"]
        except (OSError, ValueError, KeyError, TypeError, AttributeError, zipfile.BadZipFile):
            raise ValueError("RUNTIME_WHEEL_METADATA_INVALID") from None
        if pin not in approved or pin in observed or digest not in approved[pin]:
            raise ValueError("RUNTIME_WHEEL_HASH_OR_IDENTITY_MISMATCH")
        observed[pin] = {"filename": path.name, "sha256": digest}
    if set(observed) != set(pins):
        raise ValueError("RUNTIME_WHEEL_INVENTORY_INVALID")
    return observed


def select_canonical_wheel(package, wheelhouse, canonical, provenance):
    """Install a committed release selection only when rebuilt payloads match."""
    lock_path = package / "RELEASE_WHEEL.json"
    if not lock_path.exists():
        return None
    import shutil

    from private_wheels import fetch, validate_lock

    lock = json.loads(lock_path.read_bytes())
    rows = validate_lock(lock)
    if len(rows) != 1 or (rows[0]["name"], rows[0]["version"]) != (
        provenance["name"],
        provenance["version"],
    ):
        raise ValueError("CANONICAL_RELEASE_IDENTITY_MISMATCH")
    if canonical is None:
        raise ValueError("CANONICAL_RELEASE_CACHE_REQUIRED")
    fetch(lock, canonical)
    row = rows[0]
    built, selected = wheelhouse / row["filename"], canonical / row["filename"]
    if wheel_member_hashes(built) != wheel_member_hashes(selected):
        raise ValueError("CANONICAL_RELEASE_PAYLOAD_MISMATCH")
    built_hash = sha256(built.read_bytes())
    shutil.copyfile(selected, built)
    return {**row, "rebuilt_wheel_sha256": built_hash, "rebuilt_payload_match": True}


def check(
    package: Path,
    commit: str,
    private_wheelhouse: Path,
    tools: Path,
    output: Path,
    *,
    runtime_wheelhouse: Path | None = None,
    canonical_wheelhouse: Path | None = None,
) -> dict:
    if sys.version_info[:2] != (3, 12):
        raise ValueError("PYTHON_312_REQUIRED")
    package, tools, output = (p.resolve() for p in (package, tools, output))
    if output == package or package in output.parents:
        raise ValueError("OUTPUT_MUST_BE_OUTSIDE_SOURCES")
    provenance = verify_owned_source(package, commit)
    from private_wheels import fetch

    private = fetch(json.loads((package / "PRIVATE_WHEELS.json").read_bytes()), private_wheelhouse)
    verify_tools(package, tools)
    runtime = verify_runtime_wheels(package, runtime_wheelhouse, provenance)
    output.mkdir(parents=True, exist_ok=False)
    wheelhouse = output / "wheels"
    wheelhouse.mkdir()
    import shutil

    for row in private:
        shutil.copyfile(private_wheelhouse / row["filename"], wheelhouse / row["filename"])
    run([sys.executable, "-m", "hatchling", "build", "-t", "wheel", "-d", wheelhouse], cwd=package)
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
    canonical_selection = select_canonical_wheel(
        package, wheelhouse, canonical_wheelhouse, provenance
    )
    environment = output / "installed"
    venv.EnvBuilder(with_pip=True).create(environment)
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    run(
        [python, "-I", "-m", "pip", "install", "--no-index", "--find-links", tools, "pytest==9.0.2"]
    )
    if runtime:
        run(
            [
                python,
                "-I",
                "-m",
                "pip",
                "install",
                "--no-index",
                "--no-deps",
                "--require-hashes",
                "--find-links",
                runtime_wheelhouse,
                "-r",
                package / "ci/requirements-runtime.txt",
            ]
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
    external_names = {pin.split("==")[0] for pin in provenance.get("external_dependencies", [])}
    blocked = ["synthetic_truth", "asrs_study", "spacy", "pandas", "requests", "jsonschema"]
    blocked += [name for name in ("numpy", "scipy") if name not in external_names]
    run(
        [
            python,
            "-I",
            "-c",
            "import importlib.util as u; "
            + f"assert all(u.find_spec(n) is None for n in {tuple(blocked)!r})",
        ]
    )
    tests = run([python, "-I", "-m", "pytest", "-q", "-o", "pythonpath="], cwd=package)
    expected_probe = any(
        "immutable-artifacts-probe"
        in tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"].get(
            "scripts", {}
        )
        for root in [package]
    )
    probe_entries = json.loads(
        run(
            [
                python,
                "-I",
                "-c",
                "import json,importlib.metadata as m; "
                "print(json.dumps([e.value for e in m.entry_points(group='console_scripts') "
                "if e.name=='immutable-artifacts-probe']))",
            ]
        )
    )
    expected_probe = expected_probe or any(
        row["filename"].startswith("immutable_artifacts-") for row in private
    )
    publication_probe = None
    if bool(probe_entries) != expected_probe:
        raise ValueError("PUBLICATION_PROBE_REGISTRATION_MISMATCH")
    if probe_entries:
        if probe_entries != ["immutable_artifacts.filesystem_probe:main"]:
            raise ValueError("PUBLICATION_PROBE_ENTRYPOINT_INVALID")
        directory = output / "probe-volume"
        directory.mkdir()
        command = environment / (
            "Scripts/immutable-artifacts-probe.exe"
            if os.name == "nt"
            else "bin/immutable-artifacts-probe"
        )
        publication_probe = json.loads(run([command, "--directory", directory]))
        if (
            publication_probe.get("status") != "passed"
            or publication_probe.get("probe") != "artifact-filesystem-v1"
            or publication_probe.get("study_qualification") is not False
            or publication_probe.get("directory") != str(directory.resolve())
            or any(
                publication_probe.get("checks", {}).get(name, {}).get("status") != "passed"
                for name in (
                    "single_publication",
                    "existing_target",
                    "competing_writers",
                    "temporary_cleanup",
                )
            )
        ):
            raise ValueError("PUBLICATION_PROBE_FAILED")
    distributions = sorted([*wheelhouse.glob("*.whl"), sdist])
    report = {
        "name": provenance["name"],
        "version": provenance["version"],
        "source_commit": provenance["source_commit"],
        "source_owner": provenance["repository"],
        "tracked_files": provenance["tracked_files"],
        "private_dependency_wheels": private,
        "canonical_wheel": canonical_selection,
        "external_runtime_wheels": runtime,
        "sdist_rebuild_member_parity": True,
        "installed_tests": tests.strip(),
        "publication_probe": publication_probe,
        "distributions": {p.name: sha256(p.read_bytes()) for p in distributions},
        "wheel_member_hashes": {
            p.name: wheel_member_hashes(p) for p in distributions if p.suffix == ".whl"
        },
    }
    (output / "package-check.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--private-wheelhouse", type=Path, required=True)
    parser.add_argument("--tools-wheelhouse", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--runtime-wheelhouse", type=Path)
    parser.add_argument("--canonical-wheelhouse", type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            check(
                args.package,
                args.commit,
                args.private_wheelhouse,
                args.tools_wheelhouse,
                args.output,
                runtime_wheelhouse=args.runtime_wheelhouse,
                canonical_wheelhouse=args.canonical_wheelhouse,
            ),
            indent=2,
        )
    )
