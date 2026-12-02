import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"translator"))
from dual_benchmark import run
class BenchmarkTest(unittest.TestCase):
    def test_routing_and_missed_errors(self):
        cases=[dict(source=s,context="",max_chars=20,accepted=[v]) for s,v in [("Settings","Nastaveni"),("Saving","Ukladam"),("Name","Nazev")]]
        report=run(cases,lambda s,c,l:{"Settings":"Nastaveni","Saving":"Uspora","Name":"Jmeno"}[s],lambda s,c,l:"Ukladam")
        self.assertTrue(report["routing_verified"])
        self.assertEqual(report["qwen_calls"],1)
        self.assertEqual(report["repaired"],1)
        self.assertEqual(report["missed_errors"],1)
        self.assertEqual(report["passed"],2)
