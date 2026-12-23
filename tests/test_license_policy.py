import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from license_policy import classify,publication_requirements

class LicensePolicyTest(unittest.TestCase):
    def test_notice_license_is_not_automatic_clearance(self):
        row=classify("MIT")
        self.assertEqual(row["class"],"notice")
        self.assertEqual(row["status"],"review_required")
    def test_additional_notice_is_blocked_pending_review(self):
        self.assertEqual(classify("Apache-2.0")["status"],"blocked_pending_review")
        with self.assertRaises(ValueError):publication_requirements("Apache-2.0")
    def test_reciprocal_license_is_blocked_pending_review(self):
        self.assertEqual(classify("GPL-3.0-only")["class"],"source")
        with self.assertRaises(ValueError):publication_requirements("GPL-3.0-only")
    def test_github_legacy_gpl_identifiers_are_classified_as_copyleft(self):
        for spdx in ("GPL-3.0", "GPL-2.0"):
            row=classify(spdx)
            self.assertEqual(row["class"],"source")
            self.assertEqual(row["status"],"blocked_pending_review")
            with self.assertRaises(ValueError):publication_requirements(spdx)
    def test_unknown_license_is_blocked(self):
        self.assertEqual(classify("NOASSERTION")["status"],"blocked")
        self.assertEqual(classify("MadeUp-License")["status"],"blocked")
