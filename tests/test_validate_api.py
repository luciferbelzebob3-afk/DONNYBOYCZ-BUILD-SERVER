import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from validate_api import compare

class ApiTest(unittest.TestCase):
    def test_compare(self):
        r=compare({"a":["Function","int","void"],"b":["Function","void","int"]},
                  {"a":["Function","int","void"],"b":["Function","void","char"],"c":["Variable","int",""]})
        self.assertEqual(r["missing"],["c"])
        self.assertEqual(r["matching_signatures"],["a"])
        self.assertEqual(r["changed"][0]["name"],"b")
        self.assertFalse(r["abi_verified"])
