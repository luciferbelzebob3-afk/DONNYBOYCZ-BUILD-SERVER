import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"translator"))
from pixel_validation import measure
from dual_model import propose
class PixelTest(unittest.TestCase):
    def test_repair(self):
        glyphs={chr(c):dict(advance=5,width=5,offset=0) for c in range(32,127)}
        row=dict(source="Settings",context="",decision="ui",pixel_budget=dict(font="FontPrimary",max_pixels=20,glyphs=glyphs))
        calls=[]
        def repair(s,c,l):
            calls.append(c)
            return "Nastaveni" if len(calls)==1 else "Menu"
        propose([row],lambda *a:"Nastaveni",repair)
        self.assertEqual(row["candidate"],"Menu")
        self.assertEqual(len(calls),2)
        self.assertEqual(row["pixel_validation"]["status"],"fits")
        self.assertEqual(measure(row,"Value %d")["status"],"unknown_dynamic_width")
    def test_unknown(self):
        self.assertEqual(measure({},"Text")["status"],"unknown_layout")
