import unittest

from scripts.check_model_catalog import validate


def candidate(model_id, task, fmt):
    return {
        "id": model_id,
        "task": task,
        "upstream": "example/model",
        "commit": "b" * 40,
        "path": "weights/model." + fmt,
        "bytes": 1024,
        "git_blob": "a" * 40,
        "format": fmt,
        "review_status": "rights_and_runtime_pending",
        "license_evidence": {
            "file_path": "LICENSE",
            "commit": "b" * 40,
            "file_blob": "c" * 40,
            "observed_repository_license": "GNU General Public License, version 3 (repository LICENSE text)",
            "scope": "repository_license_file_only",
            "model_weight_rights": "unverified",
            "training_dataset_rights": "unverified",
        },
    }


def valid_catalog():
    return {
        "schema_version": 2,
        "status": "candidates_only_no_execution",
        "models": [
            candidate("hornet-model", "hornet_detection", "onnx"),
            candidate("sticky-board", "varroa_sticky_board", "pt"),
            candidate("varroa-on-bee", "varroa_on_bee", "pt"),
        ],
    }


class ModelCatalogTests(unittest.TestCase):
    def test_accepts_all_tasks_only_with_pinned_blocked_candidates(self):
        rows = validate(valid_catalog())
        self.assertEqual(len(rows), 3)
        self.assertTrue(all(len(row[5]) == 40 for row in rows))

    def test_rejects_missing_or_overstated_repository_license_evidence(self):
        data = valid_catalog()
        del data["models"][0]["license_evidence"]
        with self.assertRaisesRegex(ValueError, "requires pinned repository license-file evidence"):
            validate(data)

        mutations = (
            ("commit", "d" * 40),
            ("file_blob", "not-a-git-blob"),
            ("scope", "all_rights_cleared"),
            ("model_weight_rights", "approved"),
            ("training_dataset_rights", "approved"),
        )
        for field, value in mutations:
            data = valid_catalog()
            data["models"][0]["license_evidence"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate(data)

        for field, value in (
            ("license_approved", True),
            ("unreviewed_note", "unexpected extra field"),
        ):
            data = valid_catalog()
            data["models"][0]["license_evidence"][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(
                ValueError, "requires pinned repository license-file evidence"
            ):
                validate(data)

    def test_rejects_missing_or_malformed_commit_pin(self):
        for commit in (None, "", "main", "a" * 39, "G" * 40):
            data = valid_catalog()
            if commit is None:
                del data["models"][0]["commit"]
            else:
                data["models"][0]["commit"] = commit
            with self.subTest(commit=commit), self.assertRaisesRegex(ValueError, "immutable"):
                validate(data)

    def test_rejects_candidate_without_pending_rights_and_runtime_status(self):
        data = valid_catalog()
        data["models"][0]["review_status"] = "approved"
        with self.assertRaisesRegex(ValueError, "rights/runtime pending"):
            validate(data)

    def test_rejects_execution_or_unverified_approval_fields(self):
        for field, value in (
            ("enabled", False),
            ("active", False),
            ("inference_enabled", False),
            ("deployable", False),
            ("sha256", "0" * 64),
            ("license_approved", True),
        ):
            data = valid_catalog()
            data["models"][0][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "must not contain"):
                validate(data)

    def test_rejects_windows_path_separators_and_traversal(self):
        for path in ("../model.onnx", "weights\\model.onnx", "/tmp/model.onnx", "weights//model.onnx"):
            data = valid_catalog()
            data["models"][0]["path"] = path
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "Unsafe model path"):
                validate(data)

    def test_rejects_invalid_top_level_and_boolean_schema_version(self):
        for data in (
            [],
            {"schema_version": True, "status": "candidates_only_no_execution", "models": []},
        ):
            with self.subTest(data=data), self.assertRaises(ValueError):
                validate(data)

        old_schema = valid_catalog()
        old_schema["schema_version"] = 1
        with self.assertRaisesRegex(ValueError, "Unsupported model catalog schema"):
            validate(old_schema)

    def test_rejects_unknown_top_level_and_candidate_fields(self):
        data = valid_catalog()
        data["active_model"] = "unreviewed-model"
        with self.assertRaisesRegex(ValueError, "unknown or missing top-level fields"):
            validate(data)

        data = valid_catalog()
        data["models"][0]["weights_url"] = "https://example.invalid/weights.pt"
        with self.assertRaisesRegex(ValueError, "Model candidate has unknown fields"):
            validate(data)

    def test_rejects_non_object_rows_and_unknown_tasks(self):
        data = valid_catalog()
        data["models"][0] = []
        with self.assertRaisesRegex(ValueError, "must be an object"):
            validate(data)
        data = valid_catalog()
        data["models"][0]["task"] = "other"
        with self.assertRaisesRegex(ValueError, "Unknown model task"):
            validate(data)

    def test_rejects_duplicate_ids(self):
        data = valid_catalog()
        data["models"][1]["id"] = data["models"][0]["id"]
        with self.assertRaisesRegex(ValueError, "duplicate model ID"):
            validate(data)


if __name__ == "__main__":
    unittest.main()
