"""Security regression tests for the autonomous-control workflow token scope."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "autonomous-control.yml"


class AutonomousControlWorkflowSecurityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = WORKFLOW.read_text(encoding="utf-8")

    def test_workflow_and_control_job_are_read_only(self):
        workflow_permissions = self.text.split("permissions:\n", 1)[1].split("jobs:\n", 1)[0]
        self.assertIn("contents: read", workflow_permissions)
        self.assertNotIn("issues: write", workflow_permissions)
        control_header = self.text.split("  control:\n", 1)[1].split("    steps:\n", 1)[0]
        self.assertIn("permissions:\n      contents: read", control_header)
        self.assertIn("if: github.ref == 'refs/heads/main'", control_header)
        self.assertNotIn("issues: write", control_header)

    def test_issue_write_is_isolated_to_notification_job(self):
        self.assertIn("  record-failed-checks:\n", self.text)
        notification = self.text.split("  record-failed-checks:\n", 1)[1]
        self.assertIn("needs: control", notification)
        self.assertIn("github.ref == 'refs/heads/main'", notification)
        self.assertIn("permissions:\n      issues: write", notification)
        self.assertNotIn("contents: write", notification)
        self.assertIn("needs.control.result != 'success'", notification)
        self.assertIn("CONTROL_JOB_RESULT: ${{ needs.control.result }}", notification)
        self.assertIn("needs.control.outputs.static_result", notification)
        self.assertIn("needs.control.outputs.discovery_result", notification)

    def test_public_actions_artifact_upload_is_removed(self):
        self.assertNotIn("actions/upload-artifact@", self.text)
        self.assertNotIn("actions/upload-pages-artifact@", self.text)
        self.assertNotIn("retention-days:", self.text)

    def test_control_checkout_does_not_persist_credentials(self):
        control = self.text.split("  control:\n", 1)[1].split("  record-failed-checks:\n", 1)[0]
        self.assertIn("persist-credentials: false", control)

    def test_notification_uses_a_pinned_action_and_runs_only_after_failure(self):
        self.assertIn("uses: actions/github-script@3a2844b7e9c422d3c10d287c895573f7108da1b3", self.text)
        self.assertIn("always()", self.text)
        self.assertIn("needs: control", self.text)


if __name__ == "__main__":
    unittest.main()
