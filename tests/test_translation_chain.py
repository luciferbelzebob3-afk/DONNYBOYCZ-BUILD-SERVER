import sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"translator"))
from pipeline import extract,apply,propose
from coverage import classify
from syntax_analysis import analyze
class Chain(unittest.TestCase):
    def test_inventory_to_patch(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=root/"a.c"
            p.write_text('void f(){popup_set_text(p,"Settings",0,0,0,0);open("config.txt");}')
            rows=extract(root);classify(root,rows);report=analyze(root,rows)
            self.assertEqual(report["parse_errors"],0)
            self.assertEqual([r["decision"] for r in rows],["ui","pending"])
            with patch("pipeline.translate",return_value="Nastaveni"):
                propose(rows)
            rows[0]["approved"]=True
            rows[1]["decision"]="non_ui"
            apply(root,rows)
            self.assertIn('"Nastaveni"',p.read_text())
            self.assertIn('"config.txt"',p.read_text())
    def test_changed_source_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=root/"a.c";p.write_text('char* s="Hello";')
            rows=extract(root);p.write_text('char* s="Other";')
            with self.assertRaises(ValueError):apply(root,rows)
    def test_placeholder_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=root/"a.c";p.write_text('char* s="Value %d";')
            rows=extract(root);rows[0].update(decision="ui",approved=True,candidate="Hodnota %s")
            with self.assertRaises(ValueError):apply(root,rows)
