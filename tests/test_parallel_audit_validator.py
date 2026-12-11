import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "parallel_audit_validator.py"
spec = importlib.util.spec_from_file_location("parallel_audit_validator", SCRIPT)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)

COMMIT = "a" * 40
GOOD = {
    "schema_version": 1, "audit_source": "test", "audit_generated_at": "2026-12-10T12:00:00Z",
    "source_repository": "example/apps", "source_branch": "main", "source_commit": COMMIT,
    "applications": [{
        "app_id": "example-app", "name": "Example", "source_repository": "example/apps",
        "source_branch": "main", "source_commit": COMMIT, "upstream_url": "https://github.com/example/apps",
        "author": "Author", "app_path": "applications/example", "license_spdx": "MIT",
        "license_evidence": {"evidence_urls": ["https://github.com/example/apps/blob/" + COMMIT + "/LICENSE"],
                             "license_files": [], "license_evidence_sha256": "b" * 64, "dependency_report_sha256": "c" * 64, "modification_permission": True,
                             "copyright_preservation": True, "notice_review": True,
                             "source_disclosure_review": True, "compatibility_review": True,
                             "review_approval": {"publication_allowed": True, "source_repository": "example/apps",
                               "source_commit": COMMIT, "app_path": "applications/example",
                               "dependency_review": "passed", "asset_review": "passed", "obligations_review": "passed",
                               "license_evidence_sha256": "b" * 64, "dependency_report_sha256": "c" * 64,
                               "reviewer": "reviewer", "reviewed_at": "2026-12-10T12:00:00Z"}},
        "dependencies": [], "assets": [], "translation_status": "TRANSLATION_ALLOWED",
        "redistribution_status": "REDISTRIBUTION_ALLOWED", "review_notes": []
    }]
}


class ParallelAuditValidatorTests(unittest.TestCase):
    def clone(self):
        return json.loads(json.dumps(GOOD))

    def test_complete_revision_bound_record_passes(self):
        self.assertTrue(validator.validate_document(self.clone())["valid"])

    def test_duplicate_source_revision_and_path_fails(self):
        doc = self.clone()
        doc["applications"].append(self.clone()["applications"][0])
        self.assertIn("DUPLICATE_APP", [e["code"] for e in validator.validate_document(doc)["errors"]])

    def test_translation_needs_modification_permission(self):
        doc = self.clone()
        doc["applications"][0]["license_evidence"]["modification_permission"] = False
        self.assertIn("TRANSLATION_PERMISSION_MISSING", [e["code"] for e in validator.validate_document(doc)["errors"]])

    def test_missing_license_cannot_be_allowed(self):
        doc = self.clone()
        doc["applications"][0]["license_spdx"] = None
        codes = [e["code"] for e in validator.validate_document(doc)["errors"]]
        self.assertIn("TRANSLATION_WITHOUT_LICENSE", codes)
        self.assertIn("REDISTRIBUTION_WITHOUT_LICENSE", codes)

    def test_unlisted_license_cannot_be_translation_allowed(self):
        doc = self.clone()
        doc["applications"][0]["license_spdx"] = "MadeUp-License-1.0"
        codes = [e["code"] for e in validator.validate_document(doc)["errors"]]
        self.assertIn("TRANSLATION_LICENSE_POLICY_BLOCKED", codes)

    def test_source_license_group_cannot_be_translation_allowed(self):
        doc = self.clone()
        doc["applications"][0]["license_spdx"] = "GPL-3.0"
        codes = [e["code"] for e in validator.validate_document(doc)["errors"]]
        self.assertIn("TRANSLATION_LICENSE_POLICY_BLOCKED", codes)

    def test_additional_notice_group_cannot_be_translation_allowed(self):
        doc = self.clone()
        doc["applications"][0]["license_spdx"] = "Apache-2.0"
        codes = [e["code"] for e in validator.validate_document(doc)["errors"]]
        self.assertIn("TRANSLATION_LICENSE_POLICY_BLOCKED", codes)

    def test_translation_requires_resolved_source_path(self):
        doc = self.clone()
        doc["applications"][0]["app_path"] = "UPSTREAM_PATH_UNRESOLVED/example-app"
        codes = [e["code"] for e in validator.validate_document(doc)["errors"]]
        self.assertIn("TRANSLATION_PROVENANCE_INCOMPLETE", codes)

    def test_distribution_needs_all_obligation_reviews(self):
        doc = self.clone()
        doc["applications"][0]["license_evidence"]["notice_review"] = False
        self.assertIn("DISTRIBUTION_OBLIGATIONS_INCOMPLETE",
                      [e["code"] for e in validator.validate_document(doc)["errors"]])

    def test_approval_is_bound_to_exact_revision(self):
        doc = self.clone()
        doc["applications"][0]["license_evidence"]["review_approval"]["source_commit"] = "b" * 40
        self.assertIn("REVISION_APPROVAL_MISMATCH",
                      [e["code"] for e in validator.validate_document(doc)["errors"]])

    def test_missing_asset_license_is_warning(self):
        doc = self.clone()
        doc["applications"][0]["assets"] = [{"path": "icon.png", "origin": None, "license_spdx": None}]
        self.assertIn("ASSET_PROVENANCE_INCOMPLETE",
                      [w["code"] for w in validator.validate_document(doc)["warnings"]])

    def test_invalid_json_is_reported(self):
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as handle:
            handle.write("{broken")
            path = handle.name
        try:
            self.assertEqual(validator.validate_file(path)["errors"][0]["code"], "JSON_SYNTAX")
        finally:
            Path(path).unlink()


if __name__ == "__main__":
    unittest.main()
