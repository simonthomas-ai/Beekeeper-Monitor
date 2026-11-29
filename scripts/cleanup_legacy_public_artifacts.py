#!/usr/bin/env python3
"""Dry-run-first cleanup for a fixed allowlist of legacy public Actions artifacts.

This script reads artifact metadata only. It never downloads artifact contents.
Deletion is limited to exact names created before 2026-11-29 UTC.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

REPOSITORY = "simonthomas-ai/Beekeeper-Monitor"
CUTOFF = datetime(2026, 11, 29, tzinfo=timezone.utc)
PER_PAGE = 100
MAX_PAGES = 100
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
CONFIRMATION = "DELETE-ALLOWLISTED-LEGACY-ARTIFACTS"
ALLOWED_NAMES = frozenset({
    "vespaguard-private-pwa",
    "vespaguard-pwa-preview",
    "original-velutina-images",
    "ki-cc0-quellen-prueflisten",
    "inaturalist-balanced-review-queue",
    "insect-photo-review-queue",
})


class CleanupError(RuntimeError):
    """Fail-closed artifact cleanup error."""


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
    """Select only non-expired, exact-name artifacts older than the fixed cutoff."""
    if cutoff.tzinfo is None or cutoff.utcoffset() is None:
        raise CleanupError("cutoff must be timezone-aware")
    selected: dict[int, dict] = {}
    for artifact in artifacts:
        if not isinstance(artifact, dict):
            continue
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
        candidate = {
            "id": artifact_id,
            "name": name,
            "created_at": created_at.isoformat(),
            "size_in_bytes": artifact.get("size_in_bytes")
            if type(artifact.get("size_in_bytes")) is int and artifact.get("size_in_bytes") >= 0
            else None,
        }
        previous = selected.get(artifact_id)
        if previous is not None and previous != candidate:
            raise CleanupError("conflicting metadata for duplicate artifact ID")
        selected[artifact_id] = candidate
    return [selected[key] for key in sorted(selected)]


def _request(api_base: str, token: str, path: str, method: str = "GET", opener=None):
    try:
        parsed_api = urlsplit(api_base)
        parsed_api.port  # Reject malformed ports before constructing a request.
    except (TypeError, ValueError):
        raise CleanupError("GitHub API base is invalid") from None
    if (
        parsed_api.scheme != "https"
        or not parsed_api.hostname
        or parsed_api.username is not None
        or parsed_api.password is not None
        or parsed_api.query
        or parsed_api.fragment
    ):
        raise CleanupError("GitHub API base must be a credential-free HTTPS URL")
    if not token or any(ord(char) < 33 or ord(char) > 126 for char in token):
        raise CleanupError("GITHUB_TOKEN is missing or malformed")
    request = Request(
        api_base.rstrip("/") + "/repos/" + REPOSITORY + path,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": "Bearer " + token,
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "VespaGuard-legacy-artifact-cleanup",
        },
        method=method,
    )
    try:
        with (opener or urlopen)(request, timeout=20) as response:
            status = response.status
            if method == "DELETE":
                return status, None
            body = response.read(MAX_RESPONSE_BYTES + 1)
    except HTTPError as exc:
        raise CleanupError(f"GitHub API returned HTTP {exc.code}") from None
    except (URLError, TimeoutError, OSError) as exc:
        raise CleanupError(f"GitHub API request failed: {type(exc).__name__}") from None

    if len(body) > MAX_RESPONSE_BYTES:
        raise CleanupError("GitHub API response exceeded the size limit")
    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError):
        raise CleanupError("GitHub API returned invalid JSON") from None
    if not isinstance(payload, dict):
        raise CleanupError("GitHub API response has an invalid shape")
    return status, payload


def list_artifacts(api_base: str, token: str, opener=None) -> list[dict]:
    """Fetch metadata pages only; artifact download URLs are never followed."""
    artifacts: list[dict] = []
    for page in range(1, MAX_PAGES + 1):
        status, payload = _request(
            api_base, token, f"/actions/artifacts?per_page={PER_PAGE}&page={page}", opener=opener
        )
        if status != 200:
            raise CleanupError(f"Artifact listing returned HTTP {status}")
        batch = payload.get("artifacts")
        if not isinstance(batch, list):
            raise CleanupError("Artifact listing is missing its artifacts array")
        if not all(isinstance(item, dict) for item in batch):
            raise CleanupError("Artifact listing contains an invalid entry")
        artifacts.extend(batch)
        if len(batch) < PER_PAGE:
            return artifacts
    raise CleanupError("Artifact listing exceeded the pagination safety limit")


def delete_selected(api_base: str, token: str, selected: list[dict], opener=None) -> int:
    deleted = 0
    for artifact in selected:
        artifact_id = artifact["id"]
        status, _ = _request(
            api_base, token, f"/actions/artifacts/{artifact_id}", method="DELETE", opener=opener
        )
        if status != 204:
            raise CleanupError(f"Deletion of artifact {artifact_id} returned HTTP {status}")
        deleted += 1
        print(f"deleted id={artifact_id} name={artifact['name']}")
    return deleted


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="list matching metadata only (default)")
    mode.add_argument("--delete", action="store_true", help="delete only the fixed allowlist after confirmation")
    args = parser.parse_args(argv)

    if os.environ.get("GITHUB_REPOSITORY") != REPOSITORY:
        raise CleanupError("refusing to run outside the exact target repository")
    if args.delete and os.environ.get("CONFIRM_LEGACY_ARTIFACT_CLEANUP") != CONFIRMATION:
        raise CleanupError("explicit cleanup confirmation is missing")
    token = os.environ.get("GITHUB_TOKEN", "")
    api_base = os.environ.get("GITHUB_API_URL", "https://api.github.com")
    artifacts = list_artifacts(api_base, token)
    selected = select_legacy_artifacts(artifacts)

    print(f"legacy candidates: {len(selected)} (metadata only; no artifact contents downloaded)")
    for item in selected:
        print(
            f"candidate id={item['id']} name={item['name']} "
            f"created_at={item['created_at']} size_in_bytes={item['size_in_bytes']}"
        )
    if not args.delete:
        print("DRY RUN: no artifacts deleted")
        return 0
    deleted = delete_selected(api_base, token, selected)
    print(f"deleted artifacts: {deleted}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except CleanupError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
