"""Offline tests for GBIF taxonomy audit attribution and error handling."""
import csv
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from training import audit_european_taxa


class EuropeanTaxaAuditAttributionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.input_path = self.root / "seed.csv"
        self.output_path = self.root / "audit.csv"
        self.input_path.write_text(
            "scientific_name,group,priority\nVespa velutina,hornet,critical\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.temp.cleanup()

    def _run_main(self, response=None, error=None):
        argv = [
            "audit_european_taxa.py",
            "--input",
            str(self.input_path),
            "--output",
            str(self.output_path),
            "--pause",
            "0",
        ]
        with patch.object(sys, "argv", argv), patch(
            "training.audit_european_taxa.time.sleep"
        ):
            if error is not None:
                context = patch(
                    "training.audit_european_taxa.urlopen", side_effect=error
                )
            else:
                context = patch(
                    "training.audit_european_taxa.urlopen",
                    return_value=io.BytesIO(json.dumps(response).encode("utf-8")),
                )
            with context as mocked:
                audit_european_taxa.main()
                return mocked

    def test_csv_contains_pinned_checklist_attribution_and_separate_seed_rights(self):
        response = {
            "usage": {
                "canonicalName": "Vespa velutina",
                "key": 12345,
                "status": "ACCEPTED",
            },
            "matchType": "EXACT",
            "issues": [],
        }
        mocked = self._run_main(response=response)
        request = mocked.call_args.args[0]
        query = parse_qs(urlparse(request.full_url).query)
        self.assertEqual(
            query["checklistKey"],
            ["7ddf754f-d193-4cc9-b351-99906754a03b"],
        )

        with self.output_path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["taxon_key"], "12345")
        self.assertEqual(row["review_status"], "MATCHED_NOT_VERIFIED")
        self.assertEqual(row["checklist_doi"], "10.48580/dgyy9")
        self.assertEqual(row["checklist_license"], "CC BY 4.0")
        self.assertEqual(
            row["checklist_source_url"],
            "https://www.gbif.org/dataset/7ddf754f-d193-4cc9-b351-99906754a03b",
        )
        self.assertIn("Catalogue of Life Foundation, Amsterdam, Netherlands", row["checklist_citation"])
        self.assertIn("Aalbu, R.", row["checklist_citation"])
        self.assertIn("Catalogue of Life (2026-08-26 XR)", row["checklist_citation"])
        self.assertIn("https://doi.org/10.48580/dgyy9", row["checklist_citation"])
        self.assertEqual(
            row["seed_list_rights_status"], "undeclared_pending_review"
        )
        self.assertEqual(row["seed_list_license"], "not_declared")

    def test_api_error_still_writes_attribution_and_fails_the_command(self):
        with self.assertRaisesRegex(SystemExit, "Taxonomy API errors occurred"):
            self._run_main(error=TimeoutError("mocked offline API"))

        with self.output_path.open(newline="", encoding="utf-8") as handle:
            row = next(csv.DictReader(handle))
        self.assertEqual(row["review_status"], "API_ERROR")
        self.assertEqual(row["checklist_license"], "CC BY 4.0")
        self.assertEqual(row["seed_list_license"], "not_declared")
        self.assertIn("mocked offline API", row["issues"])

    def test_attribution_constants_do_not_claim_seed_list_license(self):
        metadata = audit_european_taxa.CHECKLIST_PROVENANCE
        self.assertEqual(metadata["checklist_license"], "CC BY 4.0")
        self.assertEqual(metadata["seed_list_license"], "not_declared")
        self.assertNotEqual(
            metadata["checklist_license"], metadata["seed_list_license"]
        )


if __name__ == "__main__":
    unittest.main()
