"""Public-repository policy: browser diagnostics and PWA previews must not publish artifacts."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"
BROWSER_WORKFLOWS = ("browser.yml", "webkit.yml")
NON_PUBLISHING_PWA_WORKFLOWS = ("pages.yml", "private-pwa.yml")
FORBIDDEN_PUBLISH_MARKERS = (
    "actions/upload-artifact@",
    "actions/upload-pages-artifact@",
    "actions/deploy-pages@",
    "peaceiris/actions-gh-pages@",
    "gh-pages",
    "wrangler pages deploy",
    "netlify deploy",
    "firebase deploy",
    "aws s3 sync",
)


class PublicBrowserArtifactPolicyTests(unittest.TestCase):
    def test_browser_diagnostics_are_manual_and_ephemeral(self):
        for name in BROWSER_WORKFLOWS:
            with self.subTest(workflow=name):
                content = (WORKFLOWS / name).read_text(encoding="utf-8")
                triggers = content.split("permissions:", 1)[0]
                events = re.findall(r"(?m)^  ([A-Za-z0-9_-]+):", triggers)
                self.assertEqual(events, ["workflow_dispatch"])
                self.assertIn("permissions:\n  contents: read", content)
                self.assertNotIn("actions: write", content)
                self.assertNotIn("actions/upload-artifact@", content)
                self.assertNotIn("actions/upload-pages-artifact@", content)
                self.assertNotIn("actions/deploy-pages@", content)
                self.assertNotIn("test-results/", content)
                self.assertNotIn("playwright-report/", content)
                self.assertNotIn("retention-days:", content)
                self.assertIn("persist-credentials: false", content)
                self.assertIn("GITHUB_STEP_SUMMARY", content)

    def test_summary_explicitly_says_no_public_trace_upload(self):
        browser = (WORKFLOWS / "browser.yml").read_text(encoding="utf-8")
        webkit = (WORKFLOWS / "webkit.yml").read_text(encoding="utf-8")
        self.assertIn("No browser traces or screenshots are uploaded", browser)
        self.assertIn("No traces or screenshots are uploaded", webkit)

    def test_pages_and_private_preview_are_manual_read_only_and_non_publishing(self):
        for name in NON_PUBLISHING_PWA_WORKFLOWS:
            with self.subTest(workflow=name):
                content = (WORKFLOWS / name).read_text(encoding="utf-8")
                triggers = content.split("permissions:", 1)[0]
                events = re.findall(r"(?m)^  ([A-Za-z0-9_-]+):", triggers)
                self.assertEqual(events, ["workflow_dispatch"])
                self.assertIn("permissions:\n  contents: read", content)
                self.assertNotIn("actions: write", content)
                self.assertNotIn("pages: write", content)
                self.assertNotIn("id-token: write", content)
                for marker in FORBIDDEN_PUBLISH_MARKERS:
                    self.assertNotIn(marker, content)
                self.assertIn("persist-credentials: false", content)

    def test_pwa_workflows_explicitly_describe_local_only_staging(self):
        pages = (WORKFLOWS / "pages.yml").read_text(encoding="utf-8")
        preview = (WORKFLOWS / "private-pwa.yml").read_text(encoding="utf-8")
        self.assertIn("no Pages artifact or deployment was created", pages)
        self.assertIn("no artifact upload and no deployment", preview)
        self.assertNotIn("upload", pages.lower().replace("no pages artifact", ""))
        self.assertNotIn("deploy", preview.lower().replace("no deployment", ""))


if __name__ == "__main__":
    unittest.main()
