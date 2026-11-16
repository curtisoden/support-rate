#!/usr/bin/env python3
"""PAT-backed GitHub Project operations with credential-free CLI reports."""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import stat
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REGISTRY = (
    "dba-830/dissertation_proposal_asrs/proposal/design-specification/"
    "repository-export-registry.json"
)
NAMES = {
    "support-rate",
    "llm-as-judge",
    "facet-extract",
    "llm-generation",
    "immutable-artifacts",
    "st-framework",
}
PROJECT_FIELDS = """id number title url public closed owner { ... on User { login } }
repositories(first:100) { nodes { id nameWithOwner } pageInfo { hasNextPage } }
views(first:100) { nodes { id name layout number } pageInfo { hasNextPage } }"""
FRAMEWORK_SECRET = "/repos/curtisoden/st-framework/actions/secrets/ST_SOURCE_READ_TOKEN"
FRAMEWORK_PUBLIC_KEY = "/repos/curtisoden/st-framework/actions/secrets/public-key"
PAIRED_CREATE = {
    "name": "paired-analysis",
    "private": True,
    "auto_init": True,
    "description": (
        "Paired t calculations and seeded BCa mean intervals with explicit unavailability"
    ),
    "has_issues": False,
    "has_wiki": False,
}


COUNT_MODEL_CREATE = {
    "name": "count-model-tools",
    "private": True,
    "auto_init": True,
    "description": "Paired count-model provider contracts and optional R beta-binomial execution",
    "has_issues": False,
    "has_wiki": False,
}


QUALIFICATION_CREATE = {
    "name": "qualification-tools",
    "private": True,
    "auto_init": True,
    "description": (
        "Exact interval and conditional probability-bound arithmetic with caller-owned policy"
    ),
    "has_issues": False,
    "has_wiki": False,
}


ASRS_SECRET = "/repos/curtisoden/st-asrs/actions/secrets/ST_SOURCE_READ_TOKEN"
ASRS_PUBLIC_KEY = "/repos/curtisoden/st-asrs/actions/secrets/public-key"
ASRS_CREATE = {
    "name": "st-asrs",
    "private": True,
    "auto_init": True,
    "description": (
        "ASRS Synthetic Truth instrument components with explicit qualification boundaries"
    ),
    "has_issues": False,
    "has_wiki": False,
}


def seal_secret(public_key: bytes, value: bytes) -> bytes:
    """Use optional PyNaCl only for the explicitly authorized secret upload."""
    try:
        from nacl.public import PublicKey, SealedBox

        return SealedBox(PublicKey(public_key)).encrypt(value)
    except ImportError:
        raise GitHubToolError("SECRET_ENCRYPTION_TOOL_UNAVAILABLE") from None
    except Exception:
        raise GitHubToolError("SECRET_ENCRYPTION_FAILED") from None


class GitHubToolError(Exception):
    """Contains only static reason codes, never remote messages or credentials."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise GitHubToolError("GITHUB_REDIRECT_REFUSED")


class GitHubPATClient:
    """Send a credential internally; never return it through this tool's CLI."""

    def __init__(self, credential_file: Path):
        path = credential_file.absolute()
        if path.parent.name != ".creds" or any(p.is_symlink() for p in path.parents):
            raise GitHubToolError("CREDENTIAL_PATH_INVALID")
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with os.fdopen(fd, "rb") as stream:
                info = os.fstat(stream.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid():
                    raise GitHubToolError("CREDENTIAL_FILE_INVALID")
                if stat.S_IMODE(info.st_mode) & 0o077:
                    os.fchmod(stream.fileno(), stat.S_IMODE(info.st_mode) & ~0o077)
                raw = stream.read(1025)
            if len(raw) > 1024:
                raise GitHubToolError("CREDENTIAL_FORMAT_INVALID")
            value = raw.decode("ascii").strip()
            if not re.fullmatch(r"[A-Za-z0-9_]{20,512}", value):
                raise GitHubToolError("CREDENTIAL_FORMAT_INVALID")
        except (OSError, UnicodeError):
            raise GitHubToolError("CREDENTIAL_READ_FAILED") from None
        self.__authorization = "Bearer " + value
        self.credential_kind = (
            "fine_grained_pat"
            if value.startswith("github_pat_")
            else "classic_pat"
            if value.startswith("ghp_")
            else "other"
        )
        self._opener = urllib.request.build_opener(NoRedirect())
        self.scopes: set[str] | None = None

    def __repr__(self):
        return "GitHubPATClient(host='api.github.com', credential=<redacted>)"

    def report_json(self, value: dict) -> str:
        return json.dumps(value, indent=2).replace(
            self.__authorization.removeprefix("Bearer "), "[REDACTED]"
        )

    def _request(
        self, path: str, payload: dict | None = None, *, method: str | None = None
    ) -> dict:
        secret_endpoint = path in (
            FRAMEWORK_SECRET,
            FRAMEWORK_PUBLIC_KEY,
            ASRS_SECRET,
            ASRS_PUBLIC_KEY,
        )
        verb = method or ("POST" if payload is not None else "GET")
        if secret_endpoint:
            allowed = (verb == "GET" and payload is None) or (
                path in (FRAMEWORK_SECRET, ASRS_SECRET)
                and verb == "PUT"
                and isinstance(payload, dict)
                and set(payload) == {"key_id", "encrypted_value"}
            )
            if not allowed:
                raise GitHubToolError("GITHUB_ENDPOINT_REFUSED")
        elif path == "/user/repos":
            creation_allowed = any(
                type(payload) is dict
                and set(payload) == set(template)
                and all(
                    type(payload[key]) is type(value) and payload[key] == value
                    for key, value in template.items()
                )
                for template in (
                    PAIRED_CREATE,
                    ASRS_CREATE,
                    QUALIFICATION_CREATE,
                    COUNT_MODEL_CREATE,
                )
            )
            if verb != "POST" or method is not None or not creation_allowed:
                raise GitHubToolError("GITHUB_ENDPOINT_REFUSED")
        elif path in (
            "/repos/curtisoden/paired-analysis/actions/runs?per_page=20",
            "/repos/curtisoden/st-asrs/actions/runs?per_page=20",
        ) or re.fullmatch(
            r"/repos/curtisoden/st-asrs/actions/runs/[0-9]+/jobs\?per_page=100", path
        ):
            if verb != "GET" or payload is not None or method is not None:
                raise GitHubToolError("GITHUB_ENDPOINT_REFUSED")
        elif method is not None or (
            path not in ("/user", "/graphql")
            and not re.fullmatch(r"/repos/curtisoden/[a-z][a-z0-9-]*", path)
        ):
            raise GitHubToolError("GITHUB_ENDPOINT_REFUSED")
        request = urllib.request.Request(
            "https://api.github.com" + path,
            data=json.dumps(payload).encode() if payload is not None else None,
            method=verb,
            headers={
                "Authorization": self.__authorization,
                "Accept": "application/vnd.github+json",
                "Content-Type": "application/json",
                "User-Agent": "Synthetic-Truth-WI-123",
            },
        )
        try:
            with self._opener.open(request, timeout=30) as response:
                header = response.headers.get("X-OAuth-Scopes")
                if header is not None:
                    self.scopes = {s.strip() for s in header.split(",") if s.strip()}
                body = response.read(2_000_001)
                if len(body) > 2_000_000:
                    raise GitHubToolError("GITHUB_RESPONSE_TOO_LARGE")
                if path in (FRAMEWORK_SECRET, ASRS_SECRET) and verb == "PUT":
                    if not 200 <= response.status < 300:
                        raise GitHubToolError("SECRET_WRITE_RESPONSE_INVALID")
                    return {"status_code": response.status}
            result = json.loads(body)
        except urllib.error.HTTPError as error:
            raise GitHubToolError(f"GITHUB_HTTP_{error.code}") from None
        except (OSError, ValueError, urllib.error.URLError):
            raise GitHubToolError("GITHUB_TRANSPORT_OR_JSON_FAILED") from None
        if not isinstance(result, dict):
            raise GitHubToolError("GITHUB_RESPONSE_INVALID")
        return result

    @classmethod
    def from_ci_environment(cls):
        """Use only the already approved private-dependency Actions secret."""
        # Treat installation tokens as opaque Bearer strings, including long JWT forms.
        # Reject header separators/control characters; do not infer token permissions.
        value = os.environ.get("ST_SOURCE_READ_TOKEN", "")
        if not re.fullmatch(r"[A-Za-z0-9._~+/-]{20,4096}={0,2}", value):
            raise GitHubToolError("CI_CREDENTIAL_UNAVAILABLE")
        client = cls.__new__(cls)
        client.__authorization = "Bearer " + value
        client.credential_kind = "ci_secret"
        client.scopes = None
        client._opener = urllib.request.build_opener(NoRedirect())
        return client

    def release_request(
        self,
        repository,
        operation,
        *,
        tag=None,
        commit=None,
        identity=None,
        filename=None,
        content=None,
    ):
        """Bounded private-release API; credentials never follow CDN redirects."""
        libraries = NAMES | {"paired-analysis", "qualification-tools", "count-model-tools"}
        if repository not in {"curtisoden/" + name for name in libraries}:
            raise GitHubToolError("RELEASE_REPOSITORY_REFUSED")
        prefix = "/repos/" + repository
        verb, host, body = "GET", "api.github.com", None
        binary = operation == "download"
        if operation in ("lookup", "create"):
            if not isinstance(tag, str) or not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
                raise GitHubToolError("RELEASE_TAG_INVALID")
            path = prefix + "/releases/tags/" + tag
            if operation == "create":
                if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
                    raise GitHubToolError("RELEASE_COMMIT_INVALID")
                verb, path = "POST", prefix + "/releases"
                body = json.dumps(
                    {
                        "tag_name": tag,
                        "target_commitish": commit,
                        "name": tag,
                        "body": "Verified standalone library artifacts.",
                        "draft": False,
                        "prerelease": False,
                        "generate_release_notes": False,
                    }
                ).encode()
        elif operation in ("download", "asset", "upload"):
            if type(identity) is not int or identity <= 0:
                raise GitHubToolError("RELEASE_ID_INVALID")
            path = prefix + "/releases/assets/" + str(identity)
            if operation == "upload":
                if (
                    not isinstance(filename, str)
                    or not re.fullmatch(
                        r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,180}\.(?:whl|tar\.gz|json)", filename
                    )
                    or ".." in filename
                    or not isinstance(content, bytes)
                    or not 0 < len(content) <= 8_000_000
                ):
                    raise GitHubToolError("RELEASE_ASSET_INVALID")
                host, verb, body = "uploads.github.com", "POST", content
                path = prefix + "/releases/" + str(identity) + "/assets?name=" + filename
        else:
            raise GitHubToolError("RELEASE_OPERATION_REFUSED")

        class StopRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *args, **kwargs):
                return None

        opener = getattr(self, "_release_opener", None) or urllib.request.build_opener(
            StopRedirect()
        )
        request = urllib.request.Request(
            "https://" + host + path,
            data=body,
            method=verb,
            headers={
                "Authorization": self.__authorization,
                "Accept": "application/octet-stream" if binary else "application/vnd.github+json",
                "Content-Type": "application/octet-stream"
                if operation == "upload"
                else "application/json",
                "User-Agent": "Synthetic-Truth-private-wheels",
                "X-GitHub-Api-Version": "2026-03-10",
            },
        )
        try:
            try:
                response = opener.open(request, timeout=30)
            except urllib.error.HTTPError as error:
                if operation == "lookup" and error.code == 404:
                    return None
                if not binary or error.code != 302:
                    raise
                response = error
            if response.status == 302:
                location = response.headers.get("Location", "")
                response.close()
                target = urllib.parse.urlsplit(location)
                if (
                    not binary
                    or target.scheme != "https"
                    or target.username
                    or target.password
                    or target.port not in (None, 443)
                    or target.fragment
                    or target.hostname
                    not in ("release-assets.githubusercontent.com", "objects.githubusercontent.com")
                ):
                    raise GitHubToolError("RELEASE_REDIRECT_REFUSED")
                # Deliberately construct a new request without authenticated headers.
                response = opener.open(
                    urllib.request.Request(
                        location, headers={"User-Agent": "Synthetic-Truth-private-wheels"}
                    ),
                    timeout=30,
                )
            with response:
                if not 200 <= response.status < 300:
                    raise GitHubToolError("RELEASE_STATUS_INVALID")
                raw = response.read(8_000_001)
            if len(raw) > 8_000_000:
                raise GitHubToolError("RELEASE_RESPONSE_TOO_LARGE")
            if binary:
                return raw
            result = json.loads(raw)
            if not isinstance(result, dict):
                raise GitHubToolError("RELEASE_RESPONSE_INVALID")
            return result
        except urllib.error.HTTPError as error:
            raise GitHubToolError(f"RELEASE_HTTP_{error.code}") from None
        except (OSError, ValueError, urllib.error.URLError):
            raise GitHubToolError("RELEASE_TRANSPORT_OR_JSON_FAILED") from None

    def ensure_framework_source_secret(self, source_commit: str) -> dict:
        """Encrypt this client's PAT internally for one fixed repository secret."""
        if not re.fullmatch(r"[0-9a-f]{40}", source_commit):
            raise GitHubToolError("SOURCE_COMMIT_INVALID")
        if self._request("/user").get("login") != "curtisoden":
            raise GitHubToolError("GITHUB_ACCOUNT_MISMATCH")
        remote = self._request("/repos/curtisoden/st-framework")
        if (
            str(remote.get("id")) != "1443028695"
            or remote.get("private") is not True
            or remote.get("full_name") != "curtisoden/st-framework"
        ):
            raise GitHubToolError("GITHUB_REPOSITORY_MISMATCH")
        expression = (
            source_commit + ":dba-830/dissertation_proposal_asrs/synthetic_truth_app/"
            "libraries/support-rate/pyproject.toml"
        )
        source = self.graphql(
            'query($path:String!){repository(owner:"curtisoden",name:"Synthetic-Truth")'
            "{isPrivate object(expression:$path){... on Blob{byteSize}}}}",
            {"path": expression},
        )["repository"]
        if (
            not source
            or not source["isPrivate"]
            or not (source.get("object") or {}).get("byteSize")
        ):
            raise GitHubToolError("PRIVATE_SOURCE_READ_UNVERIFIED")
        key = self._request(FRAMEWORK_PUBLIC_KEY)
        try:
            public_key = base64.b64decode(key["key"], validate=True)
            if len(public_key) != 32 or not isinstance(key["key_id"], str) or not key["key_id"]:
                raise ValueError
        except (KeyError, TypeError, ValueError):
            raise GitHubToolError("SECRET_PUBLIC_KEY_INVALID") from None
        encrypted = seal_secret(public_key, self.__authorization.removeprefix("Bearer ").encode())
        result = self._request(
            FRAMEWORK_SECRET,
            {
                "key_id": key["key_id"],
                "encrypted_value": base64.b64encode(encrypted).decode(),
            },
            method="PUT",
        )
        metadata = self._request(FRAMEWORK_SECRET)
        if metadata.get("name") != "ST_SOURCE_READ_TOKEN":
            raise GitHubToolError("SECRET_METADATA_READBACK_MISMATCH")
        return {
            "repository": "curtisoden/st-framework",
            "secret_name": "ST_SOURCE_READ_TOKEN",
            "write_status": result["status_code"],
            "metadata_readback_verified": True,
            "private_source_read_verified": True,
        }

    def ensure_asrs_source_secret(self, source_commit: str, repository_id: str) -> dict:
        """Use the researcher-approved PAT for one fixed ASRS repository secret."""
        if not re.fullmatch(r"[0-9a-f]{40}", source_commit) or not re.fullmatch(
            r"[0-9]+", repository_id
        ):
            raise GitHubToolError("ASRS_SECRET_IDENTITY_INVALID")
        if self._request("/user").get("login") != "curtisoden":
            raise GitHubToolError("GITHUB_ACCOUNT_MISMATCH")
        remote = self._request("/repos/curtisoden/st-asrs")
        if (
            str(remote.get("id")) != repository_id
            or remote.get("private") is not True
            or remote.get("full_name") != "curtisoden/st-asrs"
        ):
            raise GitHubToolError("ASRS_SECRET_REPOSITORY_MISMATCH")
        source = self.graphql(
            'query($path:String!){repository(owner:"curtisoden",name:"Synthetic-Truth")'
            "{isPrivate object(expression:$path){...on Blob{byteSize}}}}",
            {
                "path": source_commit + ":dba-830/dissertation_proposal_asrs/synthetic_truth_app/"
                "src/asrs_study/code_identity.py"
            },
        )["repository"]
        if (
            not source
            or not source["isPrivate"]
            or not (source.get("object") or {}).get("byteSize")
        ):
            raise GitHubToolError("PRIVATE_SOURCE_READ_UNVERIFIED")
        key = self._request(ASRS_PUBLIC_KEY)
        try:
            public_key = base64.b64decode(key["key"], validate=True)
            if len(public_key) != 32 or not isinstance(key["key_id"], str) or not key["key_id"]:
                raise ValueError
        except (KeyError, TypeError, ValueError):
            raise GitHubToolError("SECRET_PUBLIC_KEY_INVALID") from None
        encrypted = seal_secret(public_key, self.__authorization.removeprefix("Bearer ").encode())
        result = self._request(
            ASRS_SECRET,
            {"key_id": key["key_id"], "encrypted_value": base64.b64encode(encrypted).decode()},
            method="PUT",
        )
        metadata = self._request(ASRS_SECRET)
        if metadata.get("name") != "ST_SOURCE_READ_TOKEN":
            raise GitHubToolError("SECRET_METADATA_READBACK_MISMATCH")
        return {
            "repository": "curtisoden/st-asrs",
            "repository_id": repository_id,
            "secret_name": "ST_SOURCE_READ_TOKEN",
            "write_status": result["status_code"],
            "metadata_readback_verified": True,
            "private_source_read_verified": True,
        }

    def graphql(self, query: str, variables: dict) -> dict:
        response = self._request("/graphql", {"query": query, "variables": variables})
        if response.get("errors"):
            if any(error.get("type") == "FORBIDDEN" for error in response["errors"]):
                raise GitHubToolError("GITHUB_GRAPHQL_FORBIDDEN")
            raise GitHubToolError("GITHUB_GRAPHQL_REJECTED")
        if not isinstance(response.get("data"), dict):
            raise GitHubToolError("GITHUB_GRAPHQL_DATA_INVALID")
        return response["data"]

    def list_projects(self) -> list[dict]:
        projects = []
        cursor = None
        while True:
            data = self.graphql(
                'query Projects($cursor:String) { user(login:"curtisoden") { '
                "projectsV2(first:100,after:$cursor) { nodes { "
                + PROJECT_FIELDS
                + " } pageInfo { hasNextPage endCursor } } } }",
                {"cursor": cursor},
            )["user"]["projectsV2"]
            projects.extend(data["nodes"])
            if not data["pageInfo"]["hasNextPage"]:
                return projects
            next_cursor = data["pageInfo"]["endCursor"]
            if not next_cursor or next_cursor == cursor:
                raise GitHubToolError("GITHUB_PAGINATION_INVALID")
            cursor = next_cursor


def verify(client: GitHubPATClient, registry: dict) -> dict:
    if (
        registry["owner"] != "curtisoden"
        or registry["visibility"] != "private"
        or {r["name"] for r in registry["repositories"]} != NAMES
        or len(registry["repositories"]) != 6
    ):
        raise GitHubToolError("REGISTRY_TARGETS_INVALID")
    user = client._request("/user")
    if user.get("login") != "curtisoden":
        raise GitHubToolError("GITHUB_ACCOUNT_MISMATCH")
    if client.scopes is not None and "project" not in client.scopes:
        raise GitHubToolError("PROJECT_WRITE_SCOPE_MISSING")
    declared = None if client.scopes is None else "project" in client.scopes
    for item in registry["repositories"]:
        remote = client._request("/repos/curtisoden/" + item["name"])
        if (
            str(remote.get("id")) != str(item["repository_id"])
            or remote.get("full_name") != "curtisoden/" + item["name"]
            or remote.get("private") is not True
        ):
            raise GitHubToolError("GITHUB_REPOSITORY_MISMATCH")
    try:
        projects = client.list_projects()
    except GitHubToolError as error:
        if (
            str(error) == "GITHUB_GRAPHQL_FORBIDDEN"
            and getattr(client, "credential_kind", None) == "fine_grained_pat"
        ):
            raise GitHubToolError("USER_PROJECTS_UNSUPPORTED_FINE_GRAINED_PAT") from None
        raise
    return {
        "authenticated_login": "curtisoden",
        "project_read_verified": True,
        "project_write_scope_declared": declared,
        "project_write_verified": False,
        "private_repositories_verified": sorted(NAMES),
        "projects": projects,
        "owner_node_id": user["node_id"],
    }


def ensure_project(client: GitHubPATClient, report: dict, registry: dict) -> dict:
    matches = [p for p in report["projects"] if p["title"] == "genai-tools"]
    if len(matches) > 1:
        raise GitHubToolError("PROJECT_TITLE_AMBIGUOUS")
    if matches:
        project = matches[0]
        if project["public"] or project["closed"] or project["owner"].get("login") != "curtisoden":
            raise GitHubToolError("EXISTING_PROJECT_POLICY_MISMATCH")
    else:
        project = client.graphql(
            "mutation Create($owner:ID!) { createProjectV2(input:{ownerId:$owner,"
            'title:"genai-tools"}) { projectV2 { ' + PROJECT_FIELDS + " } } }",
            {"owner": report["owner_node_id"]},
        )["createProjectV2"]["projectV2"]
    if (
        project["repositories"]["pageInfo"]["hasNextPage"]
        or project["views"]["pageInfo"]["hasNextPage"]
    ):
        raise GitHubToolError("PROJECT_INVENTORY_TOO_LARGE")
    client.graphql(
        "mutation Private($id:ID!) { updateProjectV2(input:{projectId:$id,public:false}) "
        "{ projectV2 { id public } } }",
        {"id": project["id"]},
    )
    linked = {node["nameWithOwner"] for node in project["repositories"]["nodes"]}
    for item in registry["repositories"]:
        if "curtisoden/" + item["name"] not in linked:
            remote = client._request("/repos/curtisoden/" + item["name"])
            client.graphql(
                "mutation Link($project:ID!,$repo:ID!) { linkProjectV2ToRepository(input:"
                "{projectId:$project,repositoryId:$repo}) { repository { id } } }",
                {"project": project["id"], "repo": remote["node_id"]},
            )
    if not any(view["layout"] == "BOARD_LAYOUT" for view in project["views"]["nodes"]):
        client.graphql(
            "mutation Board($id:ID!) { createProjectV2View(input:{projectId:$id,"
            'name:"Libraries",layout:BOARD_LAYOUT}) { projectV2View { id } } }',
            {"id": project["id"]},
        )
    fresh = next((p for p in client.list_projects() if p["id"] == project["id"]), None)
    expected = {"curtisoden/" + name for name in NAMES}
    if (
        fresh is None
        or fresh["public"]
        or fresh["closed"]
        or not expected.issubset({n["nameWithOwner"] for n in fresh["repositories"]["nodes"]})
        or not any(v["layout"] == "BOARD_LAYOUT" for v in fresh["views"]["nodes"])
    ):
        raise GitHubToolError("PROJECT_READBACK_MISMATCH")
    return {
        "title": "genai-tools",
        "id": fresh["id"],
        "number": fresh["number"],
        "url": fresh["url"],
        "visibility": "private",
        "status": "verified",
        "linked_repositories": sorted(expected),
        "board_views": [
            {k: v[k] for k in ("id", "name", "layout", "number")}
            for v in fresh["views"]["nodes"]
            if v["layout"] == "BOARD_LAYOUT"
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=("verify", "ensure-project", "ensure-framework-source-secret")
    )
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[4])
    parser.add_argument("--credential-file", type=Path, default=Path(".creds/github-st.pat"))
    args = parser.parse_args()
    try:
        repo = args.repo.resolve()
        credential_file = args.credential_file
        if not credential_file.is_absolute():
            credential_file = repo / credential_file
        credential_file = Path(os.path.abspath(credential_file))
        if credential_file.parent != repo / ".creds":
            raise GitHubToolError("CREDENTIAL_PATH_INVALID")
        ignored = subprocess.run(
            ["git", "-C", str(repo), "check-ignore", "-q", str(credential_file.relative_to(repo))],
            capture_output=True,
            check=False,
        )
        if ignored.returncode != 0:
            raise GitHubToolError("CREDENTIAL_MUST_BE_GIT_IGNORED")
        registry = json.loads((repo / REGISTRY).read_bytes())
        client = GitHubPATClient(credential_file)
        if args.action == "ensure-framework-source-secret":
            validation = repo / (
                "dba-830/dissertation_proposal_asrs/proposal/design-specification/"
                "repository-maintenance-validation.json"
            )
            source_commit = json.loads(validation.read_bytes())["source_commit"]
            print(client.report_json(client.ensure_framework_source_secret(source_commit)))
            return 0
        report = verify(client, registry)
        if args.action == "ensure-project":
            report["project"] = ensure_project(client, report, registry)
            report["project_write_verified"] = True
        report.pop("projects")
        report.pop("owner_node_id")
        print(client.report_json(report))
        return 0
    except GitHubToolError as error:
        print(json.dumps({"ok": False, "reason": str(error)}))
        return 2
    except Exception:
        print(json.dumps({"ok": False, "reason": "UNEXPECTED_FAILURE_DETAILS_SUPPRESSED"}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
