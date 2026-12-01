import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"translator"))
from dataflow import resolve
class FlowTest(unittest.TestCase):
    def run_case(self,extra):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);text='static const char* const title = "Hello";\nvoid f(){popup_set_text(p,title,0,0,0,0);'+extra+'}'
            (root/"a.c").write_text(text)
            pos=text.index('"')
            rows=[dict(path="a.c",start=pos,end=pos+7,source="Hello",decision="pending")]
            resolve(root,rows,{"popup_set_text":1})
            return rows[0]["decision"]
    def test_ui_only(self):self.assertEqual(self.run_case(""),"ui")
    def test_mixed(self):self.assertEqual(self.run_case("strcmp(title,x);"),"pending")
