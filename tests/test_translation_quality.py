import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"translator"))
from quality_test import evaluate
class QualityTest(unittest.TestCase):
    case={"source":"Value: %d","accepted":["Hodnota: %d"],"max_chars":20,"context":"UI"}
    def test_correct(self):self.assertTrue(evaluate(self.case,lambda *a:"Hodnota: %d")["passed"])
    def test_unchanged(self):self.assertFalse(evaluate(self.case,lambda *a:"Value: %d")["passed"])
    def test_wrong_token(self):self.assertFalse(evaluate(self.case,lambda *a:"Hodnota: %s")["passed"])
    def test_wrong_language(self):self.assertFalse(evaluate(self.case,lambda *a:"Wert: %d")["passed"])
