import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"translator"))
from dual_model import propose
class DualTest(unittest.TestCase):
    def test_only_failed_repaired(self):
        calls=[]
        rows=[dict(source=s,context="",decision="ui") for s in ("Settings","Saving","Exit")]
        def primary(s,c,l):
            calls.append(("marian",s))
            return {"Settings":"Nastaveni","Saving":"Uspora","Exit":"Vychod"}[s]
        def repair(s,c,l):
            calls.append(("qwen",s))
            return {"Saving":"Ukladam","Exit":"Odejit"}[s]
        propose(rows,primary,repair,lambda:calls.append(("prepare","qwen")))
        self.assertEqual(calls,[("marian","Settings"),("marian","Saving"),("marian","Exit"),("prepare","qwen"),("qwen","Saving"),("qwen","Exit")])
        self.assertEqual([r["candidate"] for r in rows],["Nastaveni","Ukladam","Odejit"])
    def test_no_repair_start(self):
        rows=[dict(source="Settings",context="",decision="ui")]
        propose(rows,lambda *a:"Nastaveni",lambda *a:self.fail("repair called"),lambda:self.fail("setup called"))
    def test_unresolved(self):
        rows=[dict(source="Settings",context="",decision="ui")]
        propose(rows,lambda *a:"Settings",lambda *a:"Settings")
        self.assertEqual(rows[0]["review"],"error")
