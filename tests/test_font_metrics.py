import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"translator"))
from font_metrics import width
class FontMetricsTest(unittest.TestCase):
    def test_last_glyph(self):
        glyphs={"A":{"advance":6,"width":5,"offset":0}," ":{"advance":3,"width":0,"offset":0}}
        self.assertEqual(width("AA",glyphs),11)
        self.assertEqual(width("A ",glyphs),9)
        self.assertEqual(width("",glyphs),0)
        with self.assertRaises(KeyError):width("B",glyphs)
