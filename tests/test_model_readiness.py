"""Model inventory must fail visibly without blocking software CI."""
import contextlib
import io
import os
import re
import runpy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import model_readiness


class ModelReadinessTests(unittest.TestCase):
    def test_missing_dataset_returns_failure_and_explicit_report(self):
        with tempfile.TemporaryDirectory() as directory:
            output = io.StringIO()
            with patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": ""}):
                with contextlib.redirect_stdout(output):
                    result = model_readiness.main(Path(directory))

        self.assertEqual(result, 1)
        self.assertIn("unvollständig oder inkonsistent", output.getvalue())
        self.assertIn("Provenienzmanifest", output.getvalue())
        self.assertIn("Die Modellfreigabe bleibt bis zu unabhängiger Validierung offen.", output.getvalue())

    def test_incomplete_ai_inventory_is_reported_but_not_a_software_ci_gate(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github" / "workflows" / "gesamttest.yml").read_text(encoding="utf-8")
        overall = workflow.split("      - name: Gesamtergebnis", 1)[1].split(
            "\n  beekeeper3000-bridge:", 1
        )[0]

        required_software_gates = re.findall(
            r'(?m)^\s*test "\$([A-Z_]+)" = success\s*$',
            overall
        )
        self.assertEqual(
            required_software_gates,
            ["STATIC", "ALERTTESTS", "BROWSER", "WEBKIT", "IPHONE", "IMPORTTESTS", "SITE"],
        )
        self.assertIn("MODEL_STATUS: ${{ steps.model.outcome }}", workflow)
        self.assertIn("KI-Dateninventur (nur Zählung, nicht validiert)", workflow)
        self.assertIn("id: model\n        continue-on-error: true", workflow)
        self.assertIn("TRAINING_STATUS: ${{ steps.training.outcome }}", workflow)
        self.assertIn("ANNOTATIONS_STATUS: ${{ steps.annotations.outcome }}", workflow)

    def test_autonomous_controller_separates_ai_readiness_from_software_ci(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github" / "workflows" / "autonomous-control.yml").read_text(encoding="utf-8")
        software_gate = workflow.split(
            "      - name: Fail on incomplete software checks", 1
        )[1].split("\n\n  record-failed-checks:", 1)[0]
        required_software_gates = re.findall(
            r'(?m)^\s*test "\$([A-Z_]+)" = success\s*$',
            software_gate
        )
        self.assertEqual(
            required_software_gates,
            ["STATIC_RESULT", "BROWSER_RESULT", "DISCOVERY_RESULT"],
        )
        issue_condition = workflow.split("  record-failed-checks:", 1)[1].split(
            "    runs-on:", 1
        )[0]
        self.assertNotIn("readiness_result", issue_condition)
        self.assertIn("READINESS_RESULT: ${{ needs.control.outputs.readiness_result }}", workflow)

        report = (root / "scripts" / "autonomous_control_report.py").read_text(encoding="utf-8")
        self.assertIn("KI-Datenbereitschaft (separate Freigabesperre)", report)
        self.assertIn("BLOCKIERT", report)
        self.assertIn("KI-Bereitschaft ist eine separate Freigabesperre", report)

    def test_report_marks_missing_real_dataset_as_blocked_in_german(self):
        root = Path(__file__).resolve().parents[1]
        output = io.StringIO()
        env = {
            "STATIC_RESULT": "success",
            "BROWSER_RESULT": "success",
            "DISCOVERY_RESULT": "success",
            "READINESS_RESULT": "failure",
            "GITHUB_STEP_SUMMARY": "",
        }
        with patch.dict(os.environ, env):
            with contextlib.redirect_stdout(output):
                runpy.run_path(
                    str(root / "scripts" / "autonomous_control_report.py"),
                    run_name="__main__",
                )
        self.assertIn("KI-Datenbereitschaft (separate Freigabesperre)", output.getvalue())
        self.assertIn("BLOCKIERT", output.getvalue())
        self.assertIn("Keine Bilder heruntergeladen oder freigegeben", output.getvalue())


    def test_deployment_docs_reflect_public_site_healthcheck(self):
        root = Path(__file__).resolve().parents[1]
        readme = (root / "README.md").read_text(encoding="utf-8")
        deployment = (root / "docs" / "DEPLOYMENT.md").read_text(encoding="utf-8")

        self.assertIn("44923717137", readme)
        self.assertIn("15:53 UTC", readme)
        self.assertIn("44923717137", deployment)
        self.assertIn("öffentlich", deployment)
        self.assertIn("erreichbar", deployment)
        self.assertNotIn("nicht erreichbar/verifizierbar gewesen", readme)
        self.assertNotIn(
            "Die Erreichbarkeit und der Inhalt einer bestehenden Pages-Veröffentlichung wurden nicht verifiziert.",
            deployment,
        )

        health = (root / ".github" / "workflows" / "site-health.yml").read_text(encoding="utf-8")
        self.assertIn("for page in datenschutz.html impressum.html", health)
        self.assertIn("grep -Eq '\\[[^]]+\\]'", health)
        self.assertIn("TATSÄCHLICHE NATÜRLICHE ODER JURISTISCHE PERSON", health)
        self.assertIn("MUSTER[[:space:]]*/[[:space:]]*PLATZHALTER", health)
        self.assertIn("Angaben (sind derzeit|noch) unvollständig", health)
        self.assertIn("::error::Public legal pages contain unresolved placeholders", health)
        self.assertIn("workflow_dispatch:", health)
        self.assertIn("permissions:\n  contents: read", health)
        self.assertNotIn("actions/upload-artifact", health)
        self.assertNotIn("deploy-pages", health)


if __name__ == "__main__":
    unittest.main()
