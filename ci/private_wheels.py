"""Fetch exact private release wheels into a verified, create-only offline cache."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import sys
import zipfile
from email.parser import BytesParser
from pathlib import Path, PurePosixPath

# Shared as a maintenance bootstrap script, never part of a library's runtime.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from github_project_tools import GitHubPATClient, GitHubToolError  # noqa: E402

NAMES = {
    "support-rate",
    "llm-as-judge",
    "facet-extract",
    "llm-generation",
    "immutable-artifacts",
    "st-framework",
    "paired-analysis",
    "qualification-tools",
    "count-model-tools",
}
FIELDS = {
    "name",
    "version",
    "repository",
    "commit",
    "tag",
    "release_id",
    "asset_id",
    "filename",
    "size",
    "sha256",
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def validate_lock(value):
    if (
        type(value) is not dict
        or set(value) != {"schema", "wheels"}
        or value["schema"] != "private-wheels-v1"
    ):
        raise ValueError("PRIVATE_WHEEL_LOCK_INVALID")
    if type(value["wheels"]) is not list:
        raise ValueError("PRIVATE_WHEEL_LOCK_INVALID")
    seen = set()
    for row in value["wheels"]:
        if (
            type(row) is not dict
            or set(row) != FIELDS
            or any(type(row[k]) is not str for k in FIELDS - {"release_id", "asset_id", "size"})
            or row.get("name") not in NAMES
            or row["name"] in seen
            or row["repository"] != "curtisoden/" + row["name"]
            or not isinstance(row["version"], str)
            or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", row["version"])
            or row["tag"] != "v" + row["version"]
            or not isinstance(row["commit"], str)
            or not re.fullmatch(r"[0-9a-f]{40}", row["commit"])
            or not isinstance(row["sha256"], str)
            or not re.fullmatch(r"[0-9a-f]{64}", row["sha256"])
            or any(
                type(row[k]) is not int or row[k] <= 0 for k in ("release_id", "asset_id", "size")
            )
            or row["size"] > 8_000_000
            or row["filename"]
            != row["name"].replace("-", "_") + "-" + row["version"] + "-py3-none-any.whl"
        ):
            raise ValueError("PRIVATE_WHEEL_LOCK_INVALID")
        seen.add(row["name"])
    return value["wheels"]


def verify_wheel(raw, row):
    if len(raw) != row["size"] or digest(raw) != row["sha256"]:
        raise ValueError("PRIVATE_WHEEL_HASH_MISMATCH")
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            names = [info.orig_filename for info in archive.infolist()]
            if len(names) != len(set(names)) or any(
                "\\" in n
                or "\x00" in n
                or PurePosixPath(n).is_absolute()
                or ".." in PurePosixPath(n).parts
                for n in names
            ):
                raise ValueError
            metadata_files = [n for n in names if n.endswith(".dist-info/METADATA")]
            if len(metadata_files) != 1:
                raise ValueError
            metadata = BytesParser().parsebytes(archive.read(metadata_files[0]))
            if metadata.get_all("Name") != [row["name"]] or metadata.get_all("Version") != [
                row["version"]
            ]:
                raise ValueError
    except (OSError, ValueError, KeyError, zipfile.BadZipFile):
        raise ValueError("PRIVATE_WHEEL_METADATA_INVALID") from None


def fetch(lock, directory, client=None):
    rows = validate_lock(lock)
    if any(p.is_symlink() for p in (directory, *directory.parents)):
        raise ValueError("PRIVATE_WHEEL_CACHE_SYMLINK")
    directory.mkdir(parents=True, exist_ok=True)
    result = []
    for row in rows:
        path = directory / row["filename"]
        if path.is_symlink():
            raise ValueError("PRIVATE_WHEEL_CACHE_SYMLINK")
        if path.exists():
            verify_wheel(path.read_bytes(), row)
        else:
            if client is None:
                raise ValueError("PRIVATE_WHEEL_CACHE_MISSING")
            remote = client.release_request(row["repository"], "asset", identity=row["asset_id"])
            if (
                remote.get("id") != row["asset_id"]
                or remote.get("name") != row["filename"]
                or remote.get("size") != row["size"]
                or remote.get("state") != "uploaded"
                or remote.get("digest") not in (None, "sha256:" + row["sha256"])
            ):
                raise ValueError("PRIVATE_WHEEL_ASSET_MISMATCH")
            raw = client.release_request(row["repository"], "download", identity=row["asset_id"])
            verify_wheel(raw, row)
            # Exclusive publication; a concurrent/different file is never replaced.
            with path.open("xb") as stream:
                stream.write(raw)
        result.append({"filename": row["filename"], "sha256": row["sha256"]})
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lock", type=Path, required=True)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--credential-file", type=Path)
    parser.add_argument("--ci-credential", action="store_true")
    args = parser.parse_args()
    try:
        if args.credential_file and args.ci_credential:
            raise ValueError("PRIVATE_WHEEL_CREDENTIAL_AMBIGUOUS")
        client = (
            GitHubPATClient(args.credential_file)
            if args.credential_file
            else GitHubPATClient.from_ci_environment()
            if args.ci_credential
            else None
        )
        result = fetch(json.loads(args.lock.read_bytes()), args.directory, client)
        print(json.dumps({"verified_wheels": result}, indent=2))
    except GitHubToolError as error:
        # This exception class contains only static internal reason codes.
        sys.exit(str(error))
    except (ValueError, TypeError, OSError):
        # Never echo untrusted manifest values or remote messages from CLI errors.
        sys.exit("PRIVATE_WHEEL_OPERATION_FAILED")
