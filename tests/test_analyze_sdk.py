import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from analyze_sdk import compare

class Comparison(unittest.TestCase):
    def test_exact_move(self):
        h={"sha256":"a","declarations":[]}
        c,_=compare({"new.h":h},{"old.h":h},"test")
        self.assertEqual(c[0]["new_header"],"new.h")
        self.assertEqual(c[0]["status"],"needs_review")
    def test_ambiguous(self):
        h={"sha256":"a","declarations":[]}
        c,_=compare({"a.h":h,"b.h":h},{"old.h":h},"test")
        self.assertFalse(c)
    def test_changed(self):
        c,d=compare({"a.h":{"sha256":"a","declarations":["new"]}},
                    {"a.h":{"sha256":"b","declarations":["old"]}},"test")
        self.assertFalse(c)
        self.assertEqual(d[0]["removed_declaration_hints"],["old"])
