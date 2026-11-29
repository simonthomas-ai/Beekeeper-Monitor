#!/usr/bin/env python3
"""Read-only inventory of legacy public GitHub Actions artifact metadata.

This module never downloads artifact contents and has no deletion operation.
Review the reported IDs in GitHub before any separate, manual removal.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

REPOSITORY = "simonthomas-ai/Beekeeper-Monitor"
API_BASE = "https://api.github.com"
CUTOFF = datetime(2026, 11, 29, tzinfo=timezone.utc)
PER_PAGE = 100
MAX_PAGES = 100
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
ALLOWED_NAMES = frozenset({
    "vespaguard-private-pwa",
    "vespaguard-pwa-preview",
    "original-velutina-images",
    "ki-cc0-quellen-prueflisten",
    "inaturalist-balanced-review-queue",
    "insect-photo-review-queue",
})


class InventoryError(RuntimeError):
    """Fail-closed artifact inventory error."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _open_without_redirect(request: Request, timeout: int = 20):
    return build_opener(_NoRedirect()).open(request, timeout=timeout)


def _parse_timestamp(value: object) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


def select_legacy_artifacts(artifacts: list[dict], cutoff: datetime = CUTOFF) -> list[dict]:
    """Select exact-name, non-expired artifacts created before the fixed cutoff."""
    if cutoff.tzinfo is None or cutoff.utcoffset() is None:
        raise InventoryError("cutoff must be timezone-aware")
    selected: dict[int, dict] = {}
    for artifact in artifacts:
        if not isinstance(artifact, dict):
            raise InventoryError("artifact listing contains an invalid entry")
        artifact_id = artifact.get("id")
        name = artifact.get("name")
        created_at = _parse_timestamp(artifact.get("created_at"))
        if (
            type(artifact_id) is not int
            or artifact_id <= 0
            or not isinstance(name, str)
            or name not in ALLOWED_NAMES
            or artifact.get("expired") is not False
            or created_at is None
            or created_at >= cutoff
        ):
            continue
        workflow_run = artifact.get("workflow_run")
        run_id = workflow_run.get("id") if isinstance(workflow_run, dict) else None
        candidate = {
            "id": artifact_id,
            "name": name,
            "created_at": created_at.isoformat(),
            "size_in_bytes": artifact.get("size_in_bytes")
            if type(artifact.get("size_in_bytes")) is int and artifact.get("size_in_bytes") >= 0
            else None,
            "workflow_run_id": run_id if type(run_id) is int and run_id > 0 else None,
        }
        previous = selected.get(artifact_id)
        if previous is not None and previous != candidate:
            raise InventoryError("conflicting metadata for duplicate artifact ID")
        selected[artifact_id] = candidate
    return [selected[key] for key in sorted(selected)]


def _request(api_base: str, token: str, path: str, opener=None):
    try:
        parsed_api = urlsplit(api_base)
        port = parsed_api.port
    except (TypeError, ValueError):
        raise InventoryError("GitHub API base is invalid") from None
    if (
        parsed_api.scheme != "https"
        or parsed_api.hostname != "api.github.com"
        or port not in (None, 443)
        or parsed_api.username is not None
        or parsed_api.password is not None
        or parsed_api.path not in ("", "/")
        or parsed_api.query
        or parsed_api.fragment
    ):
        raise InventoryError("GitHub.com API base must be exactly https://api.github.com")
    if not isinstance(path, str) or not re.fullmatch(
        r"/actions/artifacts\?per_page=100&page=[1-9][0-9]*", path
    ):
        raise InventoryError("artifact API path is not allowlisted")
    if (
        not isinstance(token, str)
        or not token
        or len(token) > 4096
        or any(ord(char) < 33 or ord(char) > 126 for char in token)
    ):
        raise InventoryError("GITHUB_TOKEN is missing or malformed")

    request = Request(
        API_BASE + "/repos/" + REPOSITORY + path,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": "Bearer " + token,
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "VespaGuard-legacy-artifact-inventory",
        },
        method="GET",
    )
    try:
        with (opener or _open_without_redirect)(request, timeout=20) as response:
            if response.status != 200:
                raise InventoryError(f"GitHub API returned HTTP {response.status}")
            body = response.read(MAX_RESPONSE_BYTES + 1)
    except HTTPError as exc:
        raise InventoryError(f"GitHub API returned HTTP {exc.code}") from None
    except (URLError, TimeoutError, OSError) as exc:
        raise InventoryError(f"GitHub API request failed: {type(exc).__name__}") from None

    if len(body) > MAX_RESPONSE_BYTES:
        raise InventoryError("GitHub API response exceeded the size limit")
    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError):
        raise InventoryError("GitHub API returned invalid JSON") from None
    if not isinstance(payload, dict):
        raise InventoryError("GitHub API response has an invalid shape")
    return payload


def list_artifacts(api_base: str, token: str, opener=None) -> list[dict]:
    """Fetch metadata pages only; redirects and artifact download URLs are never followed."""
    artifacts: list[dict] = []
    for page in range(1, MAX_PAGES + 1):
        payload = _request(
            api_base, token, f"/actions/artifacts?per_page={PER_PAGE}&page={page}", opener=opener
        )
        batch = payload.get("artifacts")
        if not isinstance(batch, list) or not all(isinstance(item, dict) for item in batch):
            raise InventoryError("artifact listing has an invalid artifacts array")
        artifacts.extend(batch)
        if len(batch) < PER_PAGE:
            return artifacts
    raise InventoryError("artifact listing exceeded the pagination safety limit")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="read and print metadata only (default)")
    args = parser.parse_args(argv)

    if os.environ.get("GITHUB_REPOSITORY") != REPOSITORY:
        raise InventoryError("refusing to run outside the exact target repository")
    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise InventoryError("read-only inventory is restricted to main")
    if os.environ.get("GITHUB_ACTOR") != "simonthomas-ai":
        raise InventoryError("read-only inventory is restricted to the repository owner")

    token = os.environ.get("GITHUB_TOKEN", "")
    api_base = os.environ.get("GITHUB_API_URL", API_BASE)
    artifacts = list_artifacts(api_base, token)
    selected = select_legacy_artifacts(artifacts)

    print(f"matching legacy artifacts: {len(selected)} (metadata only; no contents downloaded)")
    for item in selected:
        print(
            f"candidate id={item['id']} name={item['name']} "
            f"created_at={item['created_at']} size_in_bytes={item['size_in_bytes']} "
            f"workflow_run_id={item['workflow_run_id']}"
        )
    print("READ-ONLY INVENTORY: no artifacts deleted; review IDs before separate manual removal")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except InventoryError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
