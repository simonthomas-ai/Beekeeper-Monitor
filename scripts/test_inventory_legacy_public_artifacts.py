"""Tests for the read-only legacy Actions artifact inventory."""
from __future__ import annotations

from contextlib import redirect_stderr
from datetime import datetime, timezone
from io import StringIO
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch
from urllib.parse import urlparse

from scripts.inventory_legacy_public_artifacts import (
    ALLOWED_NAMES,
    API_BASE,
    CUTOFF,
    InventoryError,
    _NoRedirect,
    _request,
    list_artifacts,
    main,
    select_legacy_artifacts,
)


def artifact(artifact_id, name, created_at, expired=False, size=123, run_id=456):
    return {
        "id": artifact_id,
        "name": name,
        "created_at": created_at,
        "expired": expired,
        "size_in_bytes": size,
        "workflow_run": {"id": run_id},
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


class LegacyArtifactInventoryTests(unittest.TestCase):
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
        self.assertEqual(selected[0]["workflow_run_id"], 456)

    def test_rejects_naive_cutoff(self):
        with self.assertRaises(InventoryError):
            select_legacy_artifacts([], datetime(2026, 11, 29))

    def test_deduplicates_identical_artifact_metadata(self):
        row = artifact(10, "vespaguard-pwa-preview", "2026-11-26T10:00:00Z")
        self.assertEqual(len(select_legacy_artifacts([row, row])), 1)

    def test_conflicting_duplicate_ids_fail_closed(self):
        first = artifact(10, "vespaguard-pwa-preview", "2026-11-26T10:00:00Z")
        second = artifact(10, "insect-photo-review-queue", "2026-11-26T10:00:00Z")
        with self.assertRaises(InventoryError):
            select_legacy_artifacts([first, second])

    def test_invalid_artifact_entry_fails_closed(self):
        with self.assertRaises(InventoryError):
            select_legacy_artifacts([None])

    def test_paginates_metadata_and_never_follows_download_url(self):
        first_page = [artifact(i, "unrelated", "2026-11-20T10:00:00Z") for i in range(1, 101)]
        second_page = [artifact(101, "vespaguard-private-pwa", "2026-11-26T10:00:00Z")]
        opener = FakeOpener([
            FakeResponse(200, json.dumps({"artifacts": first_page}).encode()),
            FakeResponse(200, json.dumps({"artifacts": second_page}).encode()),
        ])
        rows = list_artifacts(API_BASE, "test-token", opener=opener)
        self.assertEqual(len(rows), 101)
        self.assertEqual(len(opener.requests), 2)
        paths = [urlparse(request.full_url).path for request, _ in opener.requests]
        self.assertTrue(all(path.endswith("/actions/artifacts") for path in paths))
        self.assertTrue(all("archive_download_url" not in request.full_url for request, _ in opener.requests))
        self.assertTrue(all(request.get_method() == "GET" for request, _ in opener.requests))

    def test_rejects_untrusted_api_hosts_and_paths_before_network_access(self):
        opener = FakeOpener([])
        for api_base in (
            "http://api.github.com",
            "https://user:pass@api.github.com",
            "https://api.github.com/?token=x",
            "https://evil.example",
        ):
            with self.subTest(api_base=api_base), self.assertRaises(InventoryError):
                _request(api_base, "test-token", "/actions/artifacts?per_page=100&page=1", opener)
        with self.assertRaises(InventoryError):
            _request(API_BASE, "test-token", "/actions/artifacts/123", opener)
        self.assertEqual(opener.requests, [])

    def test_redirect_handler_does_not_follow_redirects(self):
        from urllib.request import Request
        handler = _NoRedirect()
        request = Request("https://api.github.com/repos/example/repo/actions/artifacts")
        self.assertIsNone(
            handler.redirect_request(
                request, None, 302, "Found", {}, "https://evil.example/collect"
            )
        )

    def test_non_success_status_and_redirect_fail_closed(self):
        for status in (301, 302, 403, 404, 500):
            with self.subTest(status=status):
                opener = FakeOpener([FakeResponse(status)])
                with self.assertRaises(InventoryError):
                    _request(API_BASE, "test-token", "/actions/artifacts?per_page=100&page=1", opener)

    def test_oversized_and_invalid_json_responses_fail_closed(self):
        oversized = FakeOpener([FakeResponse(200, b"x" * (2 * 1024 * 1024 + 1))])
        with self.assertRaises(InventoryError):
            _request(API_BASE, "test-token", "/actions/artifacts?per_page=100&page=1", oversized)
        invalid = FakeOpener([FakeResponse(200, b"not-json")])
        with self.assertRaises(InventoryError):
            _request(API_BASE, "test-token", "/actions/artifacts?per_page=100&page=1", invalid)

    def test_main_defaults_to_read_only_inventory(self):
        env = {
            "GITHUB_REPOSITORY": "simonthomas-ai/Beekeeper-Monitor",
            "GITHUB_REF": "refs/heads/main",
            "GITHUB_ACTOR": "simonthomas-ai",
            "GITHUB_TOKEN": "test-token",
        }
        with patch.dict(os.environ, env, clear=True):
            with patch("scripts.inventory_legacy_public_artifacts.list_artifacts", return_value=[]):
                self.assertEqual(main([]), 0)

    def test_main_refuses_wrong_repository_ref_or_actor(self):
        for key, value in (
            ("GITHUB_REPOSITORY", "other/repository"),
            ("GITHUB_REF", "refs/heads/feature"),
            ("GITHUB_ACTOR", "another-user"),
        ):
            env = {
                "GITHUB_REPOSITORY": "simonthomas-ai/Beekeeper-Monitor",
                "GITHUB_REF": "refs/heads/main",
                "GITHUB_ACTOR": "simonthomas-ai",
                "GITHUB_TOKEN": "test-token",
            }
            env[key] = value
            with self.subTest(key=key), patch.dict(os.environ, env, clear=True):
                with patch("scripts.inventory_legacy_public_artifacts.list_artifacts") as listing:
                    with self.assertRaises(InventoryError):
                        main([])
                    listing.assert_not_called()

    def test_cli_has_no_delete_option_or_delete_function(self):
        from scripts import inventory_legacy_public_artifacts as module
        self.assertFalse(hasattr(module, "delete_selected"))
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as exc:
            main(["--delete"])
        self.assertEqual(exc.exception.code, 2)

    def test_workflow_is_manual_owner_scoped_and_read_only(self):
        workflow_path = (
            Path(__file__).resolve().parents[1]
            / ".github"
            / "workflows"
            / "inventory-legacy-public-artifacts.yml"
        )
        workflow = workflow_path.read_text(encoding="utf-8")
        self.assertIn("workflow_dispatch:", workflow)
        self.assertIn("github.ref == 'refs/heads/main'", workflow)
        self.assertIn("github.actor == 'simonthomas-ai'", workflow)
        self.assertIn("contents: read", workflow)
        self.assertIn("actions: read", workflow)
        self.assertNotIn("actions: write", workflow)
        self.assertNotIn("pull_request:", workflow)
        self.assertNotIn("push:", workflow)
        self.assertNotIn("upload-artifact", workflow)
        self.assertNotIn("deploy-pages", workflow)
        self.assertNotIn("DELETE", workflow.upper())
        self.assertIn(
            "python3 scripts/inventory_legacy_public_artifacts.py --dry-run",
            workflow,
        )

    def test_cutoff_is_fixed_and_timezone_aware(self):
        self.assertEqual(CUTOFF.isoformat(), "2026-11-29T00:00:00+00:00")
        self.assertIsNotNone(CUTOFF.tzinfo)


if __name__ == "__main__":
    unittest.main()
