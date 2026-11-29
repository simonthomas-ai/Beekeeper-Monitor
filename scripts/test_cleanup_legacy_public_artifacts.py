"""Tests for the dry-run-first legacy Actions artifact cleanup."""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
import unittest
from unittest.mock import patch
from urllib.parse import urlparse

from scripts.cleanup_legacy_public_artifacts import (
    ALLOWED_NAMES,
    CUTOFF,
    CONFIRMATION,
    REPOSITORY,
    CleanupError,
    delete_selected,
    list_artifacts,
    main,
    _request,
    select_legacy_artifacts,
)


def artifact(artifact_id, name, created_at, expired=False, size=123):
    return {
        "id": artifact_id,
        "name": name,
        "created_at": created_at,
        "expired": expired,
        "size_in_bytes": size,
        "archive_download_url": "https://example.invalid/never-follow-this",
    }


class FakeResponse:
    def __init__(self, status, payload=b""):
        self.status = status
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self, _limit=-1):
        return self.payload


class FakeOpener:
    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = []

    def __call__(self, request, timeout=20):
        self.requests.append((request, timeout))
        if not self.responses:
            raise AssertionError("unexpected extra API request")
        return self.responses.pop(0)


class LegacyArtifactCleanupTests(unittest.TestCase):
    def test_selects_only_exact_allowlisted_nonexpired_pre_cutoff_artifacts(self):
        rows = [
            artifact(1, "vespaguard-private-pwa", "2026-11-26T10:00:00Z"),
            artifact(2, "original-velutina-images", "2026-11-25T10:00:00Z"),
            artifact(3, "insect-photo-review-queue", "2026-11-21T10:00:00Z"),
            artifact(4, "unrelated-build", "2026-11-20T10:00:00Z"),
            artifact(5, "vespaguard-private-pwa", "2026-11-30T10:00:00Z"),
            artifact(6, "vespaguard-private-pwa", "2026-11-26T10:00:00Z", expired=True),
            artifact(7, "unknown", "2026-11-20T10:00:00Z"),
            {"id": 8, "name": "vespaguard-private-pwa", "created_at": "2026-11-20T10:00:00", "expired": False},
            artifact(9, ["vespaguard-private-pwa"], "2026-11-20T10:00:00Z"),
        ]
        selected = select_legacy_artifacts(rows)
        self.assertEqual([item["id"] for item in selected], [1, 2, 3])
        self.assertTrue(all(item["name"] in ALLOWED_NAMES for item in selected))

    def test_rejects_naive_cutoff(self):
        with self.assertRaises(CleanupError):
            select_legacy_artifacts([], datetime(2026, 11, 29))

    def test_deduplicates_identical_artifact_metadata(self):
        row = artifact(10, "vespaguard-pwa-preview", "2026-11-26T10:00:00Z")
        self.assertEqual(len(select_legacy_artifacts([row, row])), 1)

    def test_conflicting_duplicate_ids_fail_closed(self):
        first = artifact(10, "vespaguard-pwa-preview", "2026-11-26T10:00:00Z")
        second = artifact(10, "insect-photo-review-queue", "2026-11-26T10:00:00Z")
        with self.assertRaises(CleanupError):
            select_legacy_artifacts([first, second])

    def test_paginates_metadata_and_never_follows_download_url(self):
        first_page = [artifact(i, "unrelated", "2026-11-20T10:00:00Z") for i in range(1, 101)]
        second_page = [artifact(101, "vespaguard-private-pwa", "2026-11-26T10:00:00Z")]
        opener = FakeOpener([
            FakeResponse(200, json.dumps({"artifacts": first_page}).encode()),
            FakeResponse(200, json.dumps({"artifacts": second_page}).encode()),
        ])
        rows = list_artifacts("https://api.github.com", "test-token", opener=opener)
        self.assertEqual(len(rows), 101)
        self.assertEqual(len(opener.requests), 2)
        paths = [urlparse(request.full_url).path for request, _ in opener.requests]
        self.assertTrue(all(path.endswith("/actions/artifacts") for path in paths))
        self.assertTrue(all("archive_download_url" not in request.full_url for request, _ in opener.requests))

    def test_delete_uses_only_selected_numeric_ids(self):
        opener = FakeOpener([FakeResponse(204), FakeResponse(204)])
        selected = [
            {"id": 12, "name": "vespaguard-private-pwa"},
            {"id": 13, "name": "original-velutina-images"},
        ]
        self.assertEqual(delete_selected("https://api.github.com", "test-token", selected, opener), 2)
        self.assertEqual(
            [request.full_url for request, _ in opener.requests],
            [
                "https://api.github.com/repos/simonthomas-ai/Beekeeper-Monitor/actions/artifacts/12",
                "https://api.github.com/repos/simonthomas-ai/Beekeeper-Monitor/actions/artifacts/13",
            ],
        )
        self.assertTrue(all(request.get_method() == "DELETE" for request, _ in opener.requests))

    def test_non_204_delete_response_fails_closed(self):
        opener = FakeOpener([FakeResponse(403)])
        with self.assertRaises(CleanupError):
            delete_selected(
                "https://api.github.com",
                "test-token",
                [{"id": 99, "name": "vespaguard-private-pwa"}],
                opener,
            )

    def test_main_defaults_to_dry_run_and_never_deletes(self):
        with patch.dict(os.environ, {"GITHUB_REPOSITORY": REPOSITORY, "GITHUB_TOKEN": "test-token"}, clear=True):
            with patch("scripts.cleanup_legacy_public_artifacts.list_artifacts", return_value=[]):
                with patch("scripts.cleanup_legacy_public_artifacts.delete_selected") as delete:
                    self.assertEqual(main([]), 0)
                    delete.assert_not_called()

    def test_delete_requires_confirmation_before_listing_or_deleting(self):
        with patch.dict(os.environ, {"GITHUB_REPOSITORY": REPOSITORY, "GITHUB_TOKEN": "test-token"}, clear=True):
            with patch("scripts.cleanup_legacy_public_artifacts.list_artifacts") as listing:
                with patch("scripts.cleanup_legacy_public_artifacts.delete_selected") as delete:
                    with self.assertRaises(CleanupError):
                        main(["--delete"])
                    listing.assert_not_called()
                    delete.assert_not_called()

    def test_explicit_confirmation_is_a_distinct_fixed_string(self):
        self.assertEqual(CONFIRMATION, "DELETE-ALLOWLISTED-LEGACY-ARTIFACTS")

    def test_api_base_must_be_credential_free_https(self):
        opener = FakeOpener([])
        for api_base in ("http://api.github.com", "https://user:pass@api.github.com", "https://api.github.com/?token=x"):
            with self.subTest(api_base=api_base):
                with self.assertRaises(CleanupError):
                    _request(api_base, "test-token", "/actions/artifacts", opener=opener)
        self.assertEqual(opener.requests, [])

    def test_cutoff_is_fixed_and_timezone_aware(self):
        self.assertEqual(CUTOFF.isoformat(), "2026-11-29T00:00:00+00:00")
        self.assertIsNotNone(CUTOFF.tzinfo)


if __name__ == "__main__":
    unittest.main()
