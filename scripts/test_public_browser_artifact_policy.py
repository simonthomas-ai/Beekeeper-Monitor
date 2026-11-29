"""Public-repository policy: browser diagnostics must not upload traces or screenshots."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"
BROWSER_WORKFLOWS = ("browser.yml", "webkit.yml")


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


if __name__ == "__main__":
    unittest.main()
