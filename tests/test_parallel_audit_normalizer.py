import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "parallel_audit_normalizer.py"
SPEC = importlib.util.spec_from_file_location("parallel_audit_normalizer", SCRIPT)
NORMALIZER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(NORMALIZER)


class NormalizerTests(unittest.TestCase):
    def test_official_keeps_unknown_upstream_path_and_catalog_path_separate(self):
        raw = {"applications": [{
            "app_id": "sample", "name": None, "author": None,
            "original_url": "https://github.com/example/sample.git",
            "commit_sha": "a" * 40, "manifest_path": "applications/Tools/sample/manifest.yml",
            "spdx_license": None, "license_evidence": [],
            "dependencies": {"status": "NOT_AUDITED", "items": []},
            "submodules": {"status": "NOT_AUDITED", "items": []},
            "translation_status": "TRANSLATION_REVIEW_REQUIRED",
            "redistribution_status": "REDISTRIBUTION_REVIEW_REQUIRED"
        }]}
        app = NORMALIZER.normalize("official", raw)[0]
        self.assertEqual(app["source_repository"], "example/sample")
        self.assertEqual(app["app_path"], "UPSTREAM_PATH_UNRESOLVED/sample")
        self.assertEqual(app["catalog_manifest_path"], "applications/Tools/sample/manifest.yml")
        self.assertIsNone(app["author"])
        self.assertIsNone(app["license_spdx"])
        self.assertEqual(app["translation_status"], "TRANSLATION_REVIEW_REQUIRED")

    def test_xmasterx_does_not_inherit_collection_gpl(self):
        raw = {
            "source": {"repository": "https://github.com/xMasterX/all-the-plugins",
                       "branch": "dev", "commit_sha": "b" * 40},
            "applications": [{
                "id": "sample", "name": None, "author": None, "upstream_url": None,
                "source_path": "apps_source_code/sample", "commit_sha": "b" * 40,
                "license": "UNDECLARED_REVIEW_REQUIRED",
                "license_evidence": {"collection_license": "GPL-3.0", "app_license_path": "apps/sample/LICENSE"},
                "dependencies": {"declared_requires": ["libfoo"], "vendored_libraries": [], "submodules": []},
                "translation": {"status": "TRANSLATION_REVIEW_REQUIRED"},
                "distribution": {"status": "REDISTRIBUTION_REVIEW_REQUIRED"},
                "assets": {"files": ["apps_source_code/sample/icon.png"]}
            }]
        }
        app = NORMALIZER.normalize("xmasterx", raw)[0]
        self.assertIsNone(app["license_spdx"])
        self.assertEqual(app["license_evidence"]["unhashed_license_paths"], ["apps/sample/LICENSE"])
        self.assertEqual(app["source_repository"], "xMasterX/all-the-plugins")
        self.assertEqual(app["dependencies"][0]["name"], "libfoo")
        self.assertEqual(app["assets"][0]["license_spdx"], None)
        self.assertIn("source_record", app)

    def test_date_only_audit_timestamp_is_normalized_to_datetime(self):
        self.assertEqual(NORMALIZER.audit_timestamp({"audit_date": "2026-12-10"}),
                         "2026-12-10T00:00:00Z")

    def test_make_document_preserves_source_metadata(self):
        raw = {"audit_date": "2026-12-10", "method": "sample", "duplicates": [],
               "applications": []}
        doc = NORMALIZER.make_document("community", raw)
        self.assertEqual(doc["audit_generated_at"], "2026-12-10T00:00:00Z")
        self.assertEqual(doc["source_metadata"]["method"], "sample")
        self.assertIn("duplicates", doc["source_metadata"])

    def test_community_uses_per_application_source_commit(self):
        raw = {"applications": [{
            "id": "sample", "name": "sample",
            "source": {"repository": "RogueMaster/flipperzero-firmware-wPlugins",
                       "ref": "420", "commit_sha": "c" * 40,
                       "path": "applications/external/sample"},
            "source_commit_sha": "c" * 40,
            "license_assessment": "UNVERIFIED_CONTENT",
            "license_files": ["applications/external/sample/LICENSE"],
            "translation_status": "TRANSLATION_REVIEW_REQUIRED",
            "redistribution_status": "REDISTRIBUTION_REVIEW_REQUIRED",
            "asset_paths": ["applications/external/sample/icon.png"]
        }]}
        app = NORMALIZER.normalize("community", raw)[0]
        self.assertEqual(app["source_commit"], "c" * 40)
        self.assertEqual(app["app_path"], "applications/external/sample")
        self.assertIsNone(app["license_spdx"])
        self.assertEqual(app["license_evidence"]["unhashed_license_paths"],
                         ["applications/external/sample/LICENSE"])
        self.assertEqual(app["assets"][0]["license_spdx"], None)


if __name__ == "__main__":
    unittest.main()
