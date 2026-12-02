import sys,unittest,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"translator"))
from coverage import is_ui_argument,classify
from pipeline import extract
from syntax_analysis import analyze
class UiExpansion(unittest.TestCase):
    def test_slots(self):
        for fn,arg in [("submenu_add_lockable_item",6),("submenu_add_lockable_item",1),("submenu_change_item_label",2),("variable_item_set_locked",2),("number_input_set_header_text",1)]:
            self.assertTrue(is_ui_argument(fn,arg))
        self.assertFalse(is_ui_argument("submenu_add_lockable_item",5))
        self.assertFalse(is_ui_argument("furi_string_set_str",-1))
    def test_conditional(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/"app.c").write_text('void f(void* m,int b){submenu_set_header(m,b ? "Enabled" : "Disabled"); other(b ? "Path" : "File");}')
            rows=extract(root)
            classify(root,rows)
            analyze(root,rows)
            result={r["source"]:r["decision"] for r in rows}
            self.assertEqual(result["Enabled"],"ui")
            self.assertEqual(result["Disabled"],"ui")
            self.assertNotEqual(result["Path"],"ui")
            self.assertNotEqual(result["File"],"ui")
