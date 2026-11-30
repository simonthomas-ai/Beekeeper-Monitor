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


def _permissions_are_read_only(content: str) -> bool:
    """Check every top-level and job-level permissions map, not only the first."""
    lines = content.splitlines()
    blocks = []
    for index, line in enumerate(lines):
        match = re.match(r"^( *)permissions:\s*(.*)$", line)
        if not match:
            continue
        base_indent = len(match.group(1))
        inline = match.group(2).strip()
        if inline:
            blocks.append([inline])
            continue
        block = []
        for candidate in lines[index + 1:]:
            if not candidate.strip():
                continue
            indent = len(candidate) - len(candidate.lstrip(" "))
            if indent <= base_indent:
                break
            block.append(candidate.strip())
        blocks.append(block)
    if not blocks:
        return False
    for block in blocks:
        if block == ["{}"]:
            continue
        if not block or any(
            not re.fullmatch(r"[a-z][a-z0-9_-]*:\s*(?:read|none)", entry)
            for entry in block
        ):
            return False
    return True


class PublicBrowserArtifactPolicyTests(unittest.TestCase):
    def test_permission_policy_checks_nested_job_scopes(self):
        safe = "permissions:\n  contents: read\njobs:\n  verify:\n    permissions:\n      contents: read\n"
        unsafe_contents = "permissions:\n  contents: read\njobs:\n  publish:\n    permissions:\n      contents: write\n"
        unsafe_token = "permissions:\n  contents: read\njobs:\n  publish:\n    permissions:\n      id-token: write\n"
        self.assertTrue(_permissions_are_read_only(safe))
        self.assertFalse(_permissions_are_read_only(unsafe_contents))
        self.assertFalse(_permissions_are_read_only(unsafe_token))
        self.assertFalse(_permissions_are_read_only("jobs:\n  verify:\n    runs-on: ubuntu-latest\n"))


    def test_browser_diagnostics_are_manual_and_ephemeral(self):
        for name in BROWSER_WORKFLOWS:
            with self.subTest(workflow=name):
                content = (WORKFLOWS / name).read_text(encoding="utf-8")
                triggers = content.split("permissions:", 1)[0]
                events = re.findall(r"(?m)^  ([A-Za-z0-9_-]+):", triggers)
                self.assertEqual(events, ["workflow_dispatch"])
                self.assertTrue(_permissions_are_read_only(content))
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
                self.assertTrue(_permissions_are_read_only(content))
                self.assertNotIn("actions: write", content)
                self.assertNotIn("pages: write", content)
                self.assertNotIn("id-token: write", content)
                for marker in FORBIDDEN_PUBLISH_MARKERS:
                    self.assertNotIn(marker, content)
                self.assertIn("persist-credentials: false", content)

    def test_public_site_health_is_manual_read_only_and_non_publishing(self):
        content = (WORKFLOWS / "site-health.yml").read_text(encoding="utf-8")
        triggers = content.split("permissions:", 1)[0]
        events = re.findall(r"(?m)^  ([A-Za-z0-9_-]+):", triggers)
        self.assertEqual(events, ["workflow_dispatch"])
        self.assertTrue(_permissions_are_read_only(content))
        self.assertNotIn("actions: write", content)
        self.assertNotIn("pages: write", content)
        self.assertNotIn("id-token: write", content)
        for marker in FORBIDDEN_PUBLISH_MARKERS:
            with self.subTest(forbidden=marker):
                self.assertNotIn(marker, content)
        self.assertIn("curl --fail", content)
        self.assertIn("datenschutz.html", content)
        self.assertIn("impressum.html", content)
        self.assertIn("::error::Public legal pages contain unresolved placeholders", content)

    def test_pwa_workflows_stage_only_on_the_ephemeral_runner(self):
        pages = (WORKFLOWS / "pages.yml").read_text(encoding="utf-8")
        preview = (WORKFLOWS / "private-pwa.yml").read_text(encoding="utf-8")
        self.assertIn("Stage public PWA files only", pages)
        self.assertIn("Verify staged files without publishing", pages)
        self.assertIn("ephemeral GitHub-hosted runner", preview)
        self.assertIn("no artifact upload and no deployment", preview)


if __name__ == "__main__":
    unittest.main()
